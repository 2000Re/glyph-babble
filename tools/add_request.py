"""リクエストを requests.json に足す。  python3 tools/add_request.py "読ませる文字" [--style kaomoji|symbols]

- 書くのは読ませる文字だけ(コメントの本文や書いた人の名前は書かない)。
- 600 文字まで(1文字 0.075 秒なので、45 秒ほど)。
- excluded.json の記号(宗教・国・政治の記号)や、emoji_like.json の文字(♎ ♥ ☃ など絵文字にもなる文字)があれば足さない。
- 全部の文字が黒く出るかを tools/colorcheck.js で確かめ、出ない文字(カラー絵文字・表示できない文字)があれば足さない。
- style を省くと、空白のない 13 文字以上のかたまりがあれば symbols(折り返す)、なければ kaomoji(1つの顔を分けない)。
- 足したリクエストは、次に作る回で古い順に使われる(声はいつもの順番のまま)。
"""
import argparse, json, subprocess, sys, tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_LEN = 600

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("text")
    ap.add_argument("--style", choices=["kaomoji", "symbols"])
    a = ap.parse_args()
    text = " ".join(a.text.split())
    if not text or len(text) > MAX_LEN:
        sys.exit(f"文字数は 1〜{MAX_LEN} にしてください(今 {len(text)})")
    chars = sorted(set(text.replace(" ", "")))
    excluded = set(json.loads((ROOT / "excluded.json").read_text())["chars"])
    if set(chars) & excluded:
        sys.exit(f"宗教・国・政治の記号があるので足しません: {' '.join(c for c in chars if c in excluded)}")
    emoji_like = set(json.loads((ROOT / "emoji_like.json").read_text()))
    if set(chars) & emoji_like:
        sys.exit(f"説明欄などでカラーの絵文字になる文字があるので足しません: {' '.join(c for c in chars if c in emoji_like)}")
    with tempfile.TemporaryDirectory() as d:
        src, ok = Path(d) / "c.json", Path(d) / "ok.json"
        src.write_text(json.dumps(chars, ensure_ascii=False))
        subprocess.run(["node", str(ROOT / "tools/colorcheck.js"), str(src), str(ok)], check=True)
        good = set(json.loads(ok.read_text()))
    bad = [c for c in chars if c not in good]
    if bad:
        sys.exit(f"黒く出ない文字があるので足しません: {' '.join(bad)}")
    style = a.style or ("symbols" if max(len(w) for w in text.split(" ")) >= 13 else "kaomoji")
    p = ROOT / "requests.json"
    reqs = json.loads(p.read_text()) if p.exists() else []
    reqs.append({"text": text, "style": style, "episode": None, "added": date.today().isoformat()})
    p.write_text(json.dumps(reqs, ensure_ascii=False, indent=1) + "\n")
    print(f"足しました({style}、{len(text)} 文字)。まだ使っていないリクエスト: {sum(r['episode'] is None for r in reqs)} 件")

if __name__ == "__main__":
    main()
