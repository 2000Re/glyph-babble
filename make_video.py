"""n 回目の動画を作る。  python3 make_video.py 7  → out/7.mp4 と out/meta.json(題名・説明など、投稿用)
白い背景に黒い文字だけ。下のほう(1000px〜)を、Shorts の白い題名が読めるようになめらかに暗くする。声は1種類。鳴っている記号が1文字ずつ跳ねる。"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from episode import episode, requests
from voices import VOICES, SR, to_wav

ROOT = Path(__file__).parent
# ループしやすいように、前後の無音は短くする(最初の1コマから声が鳴り、最後から最初へすぐつながる)。
# 最後に少しだけ間を残して、くり返しの区切りが耳でも分かるようにする。
LEAD, TAIL = 0.05, 0.25

def build(n, use_request=True):
    """use_request: まだ番号のないリクエストがあれば、この回で使う(out/requests.json に番号を入れたものを書く)。"""
    reqs = requests()
    if use_request and not any(r.get("episode") == n for r in reqs):
        pending = [r for r in reqs if r.get("episode") is None]
        if pending:
            pending[0]["episode"] = n
            (ROOT / "out").mkdir(exist_ok=True)
            (ROOT / "out" / "requests.json").write_text(json.dumps(reqs, ensure_ascii=False, indent=1) + "\n")
    ep = episode(n, reqs); fn = dict(VOICES)[ep["voice"]]; K = ep["text"]
    x = fn(K); x = x / max(1e-6, np.abs(x).max()) * 0.8
    L = round(LEAD + len(x) / SR + TAIL, 2)
    a = np.zeros(int(L * SR)); a[int(LEAD * SR):int(LEAD * SR) + len(x)] = x
    out = ROOT / "out"; out.mkdir(exist_ok=True)
    wav, js, silent, mp4 = (out / f"{n}{s}" for s in (".wav", ".json", "_silent.mp4", ".mp4"))
    to_wav(wav, a)
    js.write_text(json.dumps({"k": K, "length": L, "segs": [{"a": LEAD, "b": LEAD + len(x) / SR,
                  "step": len(x) / SR / len(K)}], **ep}, ensure_ascii=False))
    subprocess.run(["node", str(ROOT / "render/render.js"), str(js), str(silent)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(silent), "-i", str(wav), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", str(mp4)], check=True)
    silent.unlink()
    subprocess.run(["node", str(ROOT / "render/thumb.js"), head_of(ep), str(out / "thumb.jpg"), style(ep)], check=True)
    (out / "meta.json").write_text(json.dumps(meta(ep, mp4.name), ensure_ascii=False, indent=1))
    print(mp4, ep["voice"], ep["kind"], L)

CREDIT = "Voice (animal, robot): animalese.js by Josh Simmons, CC BY 4.0 https://github.com/Acedio/animalese.js"

# 題名のパターン。回の番号で順に回す(8 種類。声は 5 種類なので、40 回で声と題名のすべての組み合わせが出る)。
# {x} は読ませた文字(顔文字の回なら最初の顔文字、記号の回なら最初の16文字)、{v} は声の言い方。
TITLES = [
    "How to pronounce {x}",
    "How do you say {x}?",
    "TTS tries to read {x}",
    "Can you pronounce {x}?",
    "{x} read out loud by {v}",
    "What does {x} sound like?",
    "I made TTS say {x}",
    "{x}, but it's read by {v}",
]
VOICE_WORDS = {"animal": "an animal", "beep": "beeps", "glitch": "a glitchy voice", "robot": "a robot", "8bit": "an 8-bit voice"}

def style(ep):
    """画面の並べ方。リクエストの回は requests.json の style(kaomoji か symbols)。"""
    return ep.get("style", ep["kind"])

# 絵文字としても表示してよい文字(☯ ⚧ ♣ など)。iPhone などは題名の中でカラーの絵文字で出すので、題名には入れない。
# 動画とサムネイルは自分で黒く描くので、そのまま使う。Python の emoji 2.16.0 の EMOJI_DATA から、1文字のもの
# (数字・#・* をのぞく)を取り出して作った。
EMOJI_LIKE = set(json.loads((ROOT / "emoji_like.json").read_text()))

def head_of(ep, for_title=False):
    """題名とサムネイルに入れる文字。顔文字の回なら最初の顔文字、記号の回なら最初の16文字。
    for_title のときは、絵文字にもなる文字を先にはずす(記号の回は、はずしたあとの最初の16文字)。"""
    text = ep["text"]
    if for_title:
        text = "".join(c for c in text if c not in EMOJI_LIKE and c not in "\ufe0e\ufe0f")
        text = " ".join(text.split(" ")) if style(ep) != "kaomoji" else " ".join(w for w in text.split(" ") if w)
    head = text.split(" ")[0] if style(ep) == "kaomoji" else text[:16]
    return head.replace("<", "").replace(">", "").strip()

def title_for(ep):
    head = head_of(ep, for_title=True)
    t = TITLES[(ep["n"] - 1) % len(TITLES)].format(x=head, v=VOICE_WORDS[ep["voice"]])
    return t[:100]

def meta(ep, video):
    """投稿用の題名(TITLES を回の番号で順に)と説明。題名に使えない < > は外し、100文字以内にする。"""
    # 回の番号は題名には入れず、説明欄に「Episode 9」の形で入れる(「#9」はハッシュタグになってしまうので使わない)
    lines = ["How to pronounce this:", "", ep["text"].replace("<", "").replace(">", ""), ""]
    if ep["kind"] == "request":
        lines += ["Requested in the comments. Thank you!", ""]
    # ハッシュタグは少なめに(最初のものは題名の上に出ることがある)。顔文字の回だけ #kaomoji を足す
    tags = "#tts #kaomoji #shorts" if style(ep) == "kaomoji" else "#tts #shorts"
    desc = "\n".join(lines + [f"Episode {ep['n']}", "", CREDIT, "", tags])
    return {"id": f"ep-{ep['n']}", "n": ep["n"], "title": title_for(ep), "description": desc,
            "tags": ["kaomoji", "tts", "glitch", "symbols", "shorts"], "video": video, "thumbnail": "thumb.jpg", "short": True,
            "voice": ep["voice"]}

if __name__ == "__main__":
    build(int(sys.argv[1]))
