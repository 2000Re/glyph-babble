"""n 回目の動画の中身と声を決める。
- 声: VOICES[(n-1) % 5](animal → beep → glitch → robot → 8bit → animal …)
- 中身: 奇数回は顔文字(kaomoji.json の 2000 個から 1 回 6 個ずつ順に、空白でつなぐ)、
  偶数回は記号の羅列(symbols.make、回の番号を種にする)
"""
import json
from pathlib import Path
import symbols
from voices import VOICES

KAOMOJI = json.loads((Path(__file__).parent / "kaomoji.json").read_text())
SYMBOL_LEN = 60
PER_EP = 6  # 顔文字の回 1 本に使う顔文字の数

def episode(n):
    voice, _ = VOICES[(n - 1) % len(VOICES)]
    if n % 2 == 1:
        i = (n // 2) * PER_EP % len(KAOMOJI)
        kind, text = "kaomoji", " ".join((KAOMOJI * 2)[i:i + PER_EP])
    else:
        kind, text = "symbols", symbols.make(SYMBOL_LEN, n)
    return {"n": n, "voice": voice, "kind": kind, "text": text}

if __name__ == "__main__":
    import sys
    print(json.dumps(episode(int(sys.argv[1])), ensure_ascii=False))
