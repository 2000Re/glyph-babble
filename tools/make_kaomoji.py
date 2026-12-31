"""顔文字の候補を部品の組み合わせで作り、kaomoji.json に 6000 個書く(はじめは 2000 個。同じ種のまま続けて選ぶので、最初の 2000 個は変わらない)。
部品(腕・輪郭・目・口・ほお・飾り)を決まった順に組み合わせ、決まった種で選ぶ。
使う文字はあらかじめ tools/colorcheck.js で黒く出ると確かめたもの(parts_chars.json → parts_ok.json)。"""
import itertools, json, random, sys
ARMS = [("", ""), ("ヽ", "ﾉ"), ("٩", "۶"), ("＼", "／"), ("┐", "┌"), ("ᕦ", "ᕤ"), ("⊂", "つ"), ("ლ", "ლ"),
        ("ψ", "ψ"), ("o", "o"), ("", "ﾉ"), ("", "╯"), ("ヾ", ""), ("ε=ε=┌", "┘")]
FACE = [("(", ")"), ("（", "）"), ("ʕ", "ʔ"), ("[", "]"), ("{", "}"), ("|", "|"), ("⁽", "⁾"), ("〈", "〉")]
EYES = [("◕", "◕"), ("◉", "◉"), ("•", "•"), ("°", "°"), ("^", "^"), ("´", "`"), ("・", "・"), ("⊙", "⊙"),
        ("≧", "≦"), (">", "<"), ("˘", "˘"), ("◔", "◔"), ("■", "■"), ("ò", "ó"), ("T", "T"), ("ﾟ", "ﾟ"),
        ("☆", "☆"), ("⌒", "⌒"), ("◠", "◠"), ("x", "x"), ("ㆆ", "ㆆ"), ("ᵔ", "ᵔ"), ("￣", "￣"), ("눈", "눈")]
MOUTH = ["‿", "ω", "ᴥ", "▽", "□", "Д", "益", "ε", "_", "ー", "ヮ", "∇", "〇", "ﻌ", "ʖ", "o", "д", "∀", "⌓", "﹏", "ᗜ", "⌂"]
CHEEK = [("", ""), ("｡", ""), ("*", "*"), (";", ""), ("″", ""), ("#", ""), ("๑", "๑"), ("✿", "")]
TAIL = ["", "", "", "✧", "♪", "☆", "︵┻━┻", "ｽﾔｧ…", "⁎", "!!", "?", "~♪", "…", "♡"]

def all_chars():
    s = set()
    for grp in (ARMS, FACE, EYES, CHEEK):
        for a, b in grp: s |= set(a) | set(b)
    for grp in (MOUTH, TAIL):
        for a in grp: s |= set(a)
    return sorted(c for c in s if not c.isspace())

def build(ok, n=6000, seed=2026):
    rng = random.Random(seed); seen = set(); out = []
    while len(out) < n:
        al, ar = rng.choice(ARMS); fl, fr = rng.choice(FACE); el, er = rng.choice(EYES)
        m = rng.choice(MOUTH); cl, cr = rng.choice(CHEEK); t = rng.choice(TAIL)
        k = f"{al}{fl}{cl}{el}{m}{er}{cr}{fr}{ar}{t}"
        if k in seen or not all(c in ok or c.isspace() for c in k): continue
        seen.add(k); out.append(k)
    return out

if __name__ == "__main__":
    if sys.argv[1:] == ["chars"]:
        json.dump(all_chars(), open("parts_chars.json", "w"), ensure_ascii=False)
    else:
        ok = set(json.load(open("parts_ok.json")))
        bad = [c for c in all_chars() if c not in ok]
        print("黒く出ない部品の文字(使わない):", bad)
        ks = build(ok)
        json.dump(ks, open("kaomoji.json", "w"), ensure_ascii=False, indent=0)
        print(len(ks), ks[:8])
