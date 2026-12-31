"""n 回目の動画の中身と声を決める。
- 声: VOICES[(n-1) % 5](animal → beep → glitch → robot → 8bit → animal …)
- 中身: 奇数回は顔文字(kaomoji.json の 6000 個から 1 回 6 個ずつ順に、空白でつなぐ)、
  偶数回は記号の羅列(symbols.make、回の番号を種にする)
- リクエストの回: requests.json で episode にこの回の番号が入っていれば、その文字を読む(kind "request")。
  まだ番号の入っていないリクエストは、次に作る回で古い順に使う(make_video.py が番号を入れ、投稿後にコミットする)。
  requests.json には読ませる文字だけを書く(コメントの本文や書いた人の名前は書かない)。
"""
import json
from pathlib import Path
import symbols
from voices import VOICES

ROOT = Path(__file__).parent
KAOMOJI = json.loads((ROOT / "kaomoji.json").read_text())
REQUESTS = ROOT / "requests.json"

def requests():
    return json.loads(REQUESTS.read_text()) if REQUESTS.exists() else []
SYMBOL_LEN = 60
PER_EP = 6  # 顔文字の回 1 本に使う顔文字の数

def episode(n, reqs=None):
    voice, _ = VOICES[(n - 1) % len(VOICES)]
    for r in (requests() if reqs is None else reqs):
        if r.get("episode") == n:
            return {"n": n, "voice": voice, "kind": "request", "style": r["style"], "text": r["text"]}
    if n % 2 == 1:
        i = (n // 2) * PER_EP % len(KAOMOJI)
        kind, text = "kaomoji", " ".join((KAOMOJI * 2)[i:i + PER_EP])
    else:
        kind, text = "symbols", symbols.make(SYMBOL_LEN, n)
    return {"n": n, "voice": voice, "kind": kind, "text": text}

if __name__ == "__main__":
    import sys
    print(json.dumps(episode(int(sys.argv[1])), ensure_ascii=False))
