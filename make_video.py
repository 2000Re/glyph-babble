"""n 回目の動画を out/<n>.mp4 に作る。  python3 make_video.py 7
白い背景に黒い文字だけ。声は1種類。鳴っている記号が1文字ずつ跳ねる。"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from episode import episode
from voices import VOICES, SR, to_wav

ROOT = Path(__file__).parent
LEAD, TAIL = 0.5, 0.6

def build(n):
    ep = episode(n); fn = dict(VOICES)[ep["voice"]]; K = ep["text"]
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
    print(mp4, ep["voice"], ep["kind"], L)

if __name__ == "__main__":
    build(int(sys.argv[1]))
