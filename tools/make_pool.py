"""候補の記号(pool.json)を作る。このあと node tools/colorcheck.js pool.json okchars.json で、
ブラウザに描いて黒く出るものだけを okchars.json に残す。
excluded.json の記号(宗教・国・政治の記号)と emoji_like.json の文字(絵文字にもなる文字)は候補に入れない。"""
import json
EXCLUDED = set(json.load(open("excluded.json"))["chars"]) | set(json.load(open("emoji_like.json")))
BLOCKS = [(0x2190, 0x21FF), (0x2200, 0x22FF), (0x2300, 0x23FF), (0x2500, 0x257F), (0x2580, 0x259F),
          (0x25A0, 0x25FF), (0x2600, 0x26FF), (0x2700, 0x27BF), (0x2800, 0x28FF), (0x0391, 0x03C9),
          (0x0410, 0x044F), (0x20A0, 0x20BF), (0x2A00, 0x2AFF)]
json.dump([chr(u) for a, b in BLOCKS for u in range(a, b + 1) if chr(u).isprintable() and chr(u) not in EXCLUDED], open("pool.json", "w"))
