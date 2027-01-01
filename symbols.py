"""意味のない記号の羅列を作る。okchars.json(tools/colorcheck.js でブラウザに描き、
黒く出ると確かめた記号。カラー絵文字になるもの・表示できないものは入っていない)からだけ選ぶ。"""
import json, random
from pathlib import Path
HERE = Path(__file__).parent
# excluded.json(宗教・国・政治の記号)は、okchars.json に残っていても使わない
EXCLUDED = set(json.loads((HERE / "excluded.json").read_text())["chars"])
POOL = [c for c in json.loads((HERE / "okchars.json").read_text()) if c not in EXCLUDED]

def make(n, seed):
    rng = random.Random(seed); s = ""
    while len(s) < n:
        s += rng.choice(POOL)
        if rng.random() < 0.12: s += " "
    return s.strip()
