"""上げた回の再生数・高評価数・コメント数と、チャンネルの登録者数を YouTube Data API で取り、stats.json と stats.md に書く。

daily-check.yml から1日1回。使う権限は youtube.readonly だけ(Analytics は使わない)。
コメントは数だけを記録する(本文や書いた人の名前は扱わない)。
stats.json:
  "<回の id>": {"video_id", "title", "uploaded_at", "voice", "kind", "title_pattern",
                "latest": {...}, "day1": {...}, "day3": {...}, "day7": {...}}
    各 {...} = {"at", "views", "likes", "comments", "privacy"}。day1 / day3 / day7 は投稿から1日・3日・7日たって
    最初に取った値(あとから変えない)。投稿した時刻がばらばらなので、比べるときは day1 などを使う
  "_channel": {"at", "subscribers", "views", "videos"}
stats.md には、声・中身(顔文字/記号)・題名のパターンごとの、1日目の再生数の平均も書く。
"""
import json
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

import youtube_upload as Y
from episode import episode
from make_video import TITLES

HERE = Path(__file__).parent
API = "https://www.googleapis.com/youtube/v3/"


def get(token, path, **params):
    _, _, body = Y.request(API + path + "?" + urllib.parse.urlencode(params),
                           headers={"Authorization": f"Bearer {token}"})
    return json.loads(body)


def group(stats, key, label=lambda k: k):
    """key ごとに、1日目の再生数の平均(本数)を返す。1日たっていない回は数えない。"""
    g = {}
    for k, e in stats.items():
        if k.startswith("_") or "day1" not in e:
            continue
        g.setdefault(e[key], []).append(e["day1"]["views"])
    return [f"| {label(k)} | {len(v)} | {sum(v) / len(v):.1f} |" for k, v in sorted(g.items(), key=lambda x: -sum(x[1]) / len(x[1]))]


def main():
    history = json.loads((HERE / "upload_history.json").read_text())
    sp = HERE / "stats.json"
    stats = json.loads(sp.read_text()) if sp.exists() else {}
    token = Y.connect()
    now = datetime.now(timezone.utc)
    at = now.isoformat(timespec="seconds")
    ids = [h["video_id"] for h in history]
    got = {}
    for i in range(0, len(ids), 50):
        for it in get(token, "videos", part="statistics,status", id=",".join(ids[i:i + 50])).get("items", []):
            s = it["statistics"]
            got[it["id"]] = {"at": at, "views": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)),
                             "comments": int(s.get("commentCount", 0)),
                             "privacy": it.get("status", {}).get("privacyStatus", "")}
    for h in history:
        cur = got.get(h["video_id"])
        if not cur:
            continue
        n = int(h["id"].split("-")[1]); ep = episode(n)
        e = stats.setdefault(h["id"], {"video_id": h["video_id"], "uploaded_at": h["uploaded_at"]})
        e.update({"title": h["title"], "voice": ep["voice"], "kind": ep["kind"], "title_pattern": (n - 1) % len(TITLES) + 1})
        e["latest"] = cur
        days = (now - datetime.fromisoformat(h["uploaded_at"])).total_seconds() / 86400
        for name, d in (("day1", 1), ("day3", 3), ("day7", 7)):
            if days >= d and name not in e:
                e[name] = cur
    ch = get(token, "channels", part="statistics", mine="true")["items"][0]["statistics"]
    stats["_channel"] = {"at": at, "subscribers": int(ch.get("subscriberCount", 0)),
                         "views": int(ch.get("viewCount", 0)), "videos": int(ch.get("videoCount", 0))}
    sp.write_text(json.dumps(stats, ensure_ascii=False, indent=1) + "\n")

    keys = sorted((k for k in stats if not k.startswith("_")), key=lambda k: int(k.split("-")[1]), reverse=True)
    v = lambda e, n: str(e[n]["views"]) if n in e else "-"
    rows = ["| 回 | 声 | 中身 | 題名 | 1日目 | 3日目 | 7日目 | 今 | 高評価 | コメント数 |", "|---|---|---|---|---|---|---|---|---|---|"]
    for k in keys:
        e = stats[k]
        rows.append(f"| {k} | {e['voice']} | {e['kind']} | {e['title_pattern']} | {v(e, 'day1')} | {v(e, 'day3')} | "
                    f"{v(e, 'day7')} | {e['latest']['views']} | {e['latest']['likes']} | {e['latest']['comments']} |")
    head = "| {} | 本数 | 1日目の平均 |\n|---|---|---|\n"
    c = stats["_channel"]
    md = (f"# 再生数({at[:16]} UTC)\n\n登録者 {c['subscribers']} / 総再生 {c['views']} / 動画 {c['videos']}\n\n"
          "## 1日目の再生数の平均(投稿から1日たった回だけ)\n\n"
          + head.format("声") + "\n".join(group(stats, "voice")) + "\n\n"
          + head.format("中身") + "\n".join(group(stats, "kind")) + "\n\n"
          + head.format("題名のパターン") + "\n".join(group(stats, "title_pattern", lambda p: f"{p}. {TITLES[p - 1]}")) + "\n\n"
          "## 回ごと\n\n" + "\n".join(rows) + "\n")
    (HERE / "stats.md").write_text(md)
    print(md)


if __name__ == "__main__":
    main()
