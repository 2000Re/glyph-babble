"""上げた動画の今の題名と説明欄を YouTube Data API で読み、使わないことにした文字が残っていないかを調べる。

- 使わない文字: excluded.json(宗教・国・政治などの記号)と emoji_like.json(絵文字にもなる文字)。
- 見つかった回と、その文字だけを出す。題名や説明欄の本文は出さず、どこにも残さない。
- audit.yml から手で動かす。使う権限は youtube.readonly だけ。1本 1 ユニット(50本ずつまとめて読む)。
残っていれば終了コード 1 で終わる。
"""
import json, sys, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import youtube_upload as Y

ROOT = Path(__file__).resolve().parent.parent
BAD = set(json.loads((ROOT / "excluded.json").read_text())["chars"]) | set(json.loads((ROOT / "emoji_like.json").read_text()))

def main():
    history = json.loads((ROOT / "upload_history.json").read_text())
    token = Y.connect()
    ids = [h["video_id"] for h in history]
    got = {}
    for i in range(0, len(ids), 50):
        url = "https://www.googleapis.com/youtube/v3/videos?" + urllib.parse.urlencode({"part": "snippet", "id": ",".join(ids[i:i + 50])})
        _, _, body = Y.request(url, headers={"Authorization": f"Bearer {token}"})
        for it in json.loads(body).get("items", []):
            got[it["id"]] = it["snippet"]
    found = 0
    for h in history:
        sn = got.get(h["video_id"])
        if sn is None:
            print(f"{h['id']}: 動画が見つかりません({h['video_id']})")
            continue
        t = "".join(sorted(set(sn.get("title", "")) & BAD))
        d = "".join(sorted(set(sn.get("description", "")) & BAD))
        if t or d:
            found += 1
            print(f"{h['id']}: 題名 {t or '-'} / 説明欄 {d or '-'}")
        else:
            print(f"{h['id']}: OK")
    print(f"残っている回: {found} / {len(history)}")
    sys.exit(1 if found else 0)

if __name__ == "__main__":
    main()
