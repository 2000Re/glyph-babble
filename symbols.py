"""意味のない記号の羅列を作る。okchars.json(tools/colorcheck.js でブラウザに描き、
黒く出ると確かめた記号。カラー絵文字になるもの・表示できないものは入っていない)からだけ選ぶ。"""
import json, random
from pathlib import Path
POOL = json.loads((Path(__file__).parent / "okchars.json").read_text())

def make(n, seed):
    rng = random.Random(seed); s = ""
    while len(s) < n:
        s += rng.choice(POOL)
        if rng.random() < 0.12: s += " "
    return s.strip()
