"""投稿の直前に、out/meta.json の題名と説明欄に使わない文字が入っていないかを確かめる。
使わない文字は excluded.json(宗教・国・政治などの記号)と emoji_like.json(絵文字にもなる文字)。audit_text.py と同じ基準。
1文字でもあれば、その文字を出して終了コード 1 で終わる(post.yml の generate が失敗し、上げずに Issue で知らせる)。
  python3 tools/check_meta.py out/meta.json
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
BAD = set(json.loads((ROOT / "excluded.json").read_text())["chars"]) | set(json.loads((ROOT / "emoji_like.json").read_text()))

def main(path):
    m = json.loads(Path(path).read_text())
    t = "".join(sorted(set(m["title"]) & BAD)); d = "".join(sorted(set(m["description"]) & BAD))
    if t or d:
        sys.exit(f"{m['id']}: 使わない文字が入っています。題名 {t or '-'} / 説明欄 {d or '-'}")
    print(f"{m['id']}: 題名と説明欄に使わない文字はありません")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out/meta.json")
