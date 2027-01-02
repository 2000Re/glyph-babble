"""声ごとの再生リストを作り(なければ)、playlists.json に ID を書き、上げた回を声ごとに入れる。

playlists.yml から手で動かす。トークンに youtube の権限が要る(get_youtube_refresh_token.py で取り直す)。
- 同じ題名の再生リストがもうあれば、作らずにそれを使う(二重に作らない)。
- すでに入っている動画は入れ直さない。
- ユニット: 再生リストを作る 50、動画を入れる 1本 50、一覧を読む 1。
新しい回は、youtube_upload.py が上げたときに入れる。
"""
import json, sys, urllib.parse
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import youtube_upload as Y
from voices import VOICES

API = "https://www.googleapis.com/youtube/v3/"
TITLES = {"animal": ("Animal Voice", "an animal-like babble"), "beep": ("Beep Voice", "beeps"),
          "glitch": ("Glitch Voice", "a glitchy voice"), "robot": ("Robot Voice", "a robot"),
          "8bit": ("8-bit Voice", "an 8-bit voice")}


def call(token, path, params, body=None, method=None):
    url = API + path + "?" + urllib.parse.urlencode(params)
    headers = {"Authorization": f"Bearer {token}"}
    if body is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(body).encode()
    _, _, res = Y.request(url, data=body, headers=headers, method=method)
    return json.loads(res) if res else {}


def pages(token, path, params):
    tok = None
    while True:
        r = call(token, path, dict(params, maxResults=50, **({"pageToken": tok} if tok else {})))
        yield from r.get("items", [])
        tok = r.get("nextPageToken")
        if not tok:
            return


def main():
    token = Y.connect()
    path = ROOT / "playlists.json"
    ids = json.loads(path.read_text()) if path.exists() else {}
    have = {it["snippet"]["title"]: it["id"] for it in pages(token, "playlists", {"part": "snippet", "mine": "true"})}
    for voice, _ in VOICES:
        title, words = TITLES[voice]
        if voice in ids:
            continue
        if title in have:
            ids[voice] = have[title]; print(f"使う: {title} {ids[voice]}"); continue
        r = call(token, "playlists", {"part": "snippet,status"}, {
            "snippet": {"title": title, "description": f"Kaomoji and random symbols read out loud by {words}.",
                        "defaultLanguage": "en"},
            "status": {"privacyStatus": "public"}}, "POST")
        ids[voice] = r["id"]; print(f"作った: {title} {ids[voice]}")
    path.write_text(json.dumps(ids, indent=1) + "\n")

    history = json.loads((ROOT / "upload_history.json").read_text())
    added = 0
    for voice, _ in VOICES:
        pid = ids[voice]
        inside = {it["snippet"]["resourceId"]["videoId"] for it in pages(token, "playlistItems", {"part": "snippet", "playlistId": pid})}
        for h in history:
            n = int(h["id"].split("-")[1])
            if VOICES[(n - 1) % len(VOICES)][0] != voice or h["video_id"] in inside:
                continue
            if Y.add_to_playlist(token, pid, h["video_id"]):
                added += 1
            else:
                sys.exit(1)
    print(f"入れた動画: {added} 本")


if __name__ == "__main__":
    main()
