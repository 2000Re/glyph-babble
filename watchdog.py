"""投稿が止まっていないかを調べ、GitHub Actions のステップ出力 stalled=true/false と message を書く。

post.yml の失敗は post.yml 自身が Issue にするが、cron-job.org のトークン切れなどで「起動されなかった」ときは
何も残らない。そこで watchdog.yml から6時間おきに、最後の投稿から STALL_HOURS 時間以上たっていないかを見る。
リポジトリ変数 AUTO_POST が true でない(定期投稿を止めている)ときは調べない。
"""
import json
import os
from datetime import datetime, timezone
from pathlib import Path

STALL_HOURS = 12        # 4時間おきに起動している。2回続けて抜けても 12 時間には届かない
HISTORY = Path(__file__).resolve().parent / "upload_history.json"


def check(history, auto_post, now=None):
    """(止まっているか, 説明)。"""
    now = now or datetime.now(timezone.utc)
    if auto_post != "true":
        return False, "AUTO_POST が true ではないので調べません"
    if not history:
        return False, "まだ投稿した回がありません"
    last = max(datetime.fromisoformat(h["uploaded_at"]) for h in history)
    hours = (now - last).total_seconds() / 3600
    if hours >= STALL_HOURS:
        return True, f"最後の投稿から {hours:.0f} 時間たっています(基準 {STALL_HOURS} 時間)"
    return False, f"最後の投稿から {hours:.1f} 時間(正常)"


def main():
    history = json.loads(HISTORY.read_text()) if HISTORY.exists() else []
    stalled, msg = check(history, os.environ.get("AUTO_POST", ""))
    print(msg)
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write(f"stalled={'true' if stalled else 'false'}\nmessage={msg}\n")


if __name__ == "__main__":
    main()
