"""次に出す回の番号を決める。上げた回(公開・非公開とも)のいちばん大きい番号 + 1。
(YouTube の監査が通るまでは、API で上げた動画が非公開に固定されるので、非公開の回も数える)
--scheduled のときは、前の投稿から MIN_HOURS(環境変数、なければ 20)時間たっていなければ skip。
GitHub Actions では skip と episode を出力する。"""
import json, os, sys
from datetime import datetime, timezone
from pathlib import Path

def out(**kv):
    for k, v in kv.items():
        print(f"{k}={v}")
    p = os.environ.get("GITHUB_OUTPUT")
    if p:
        with open(p, "a") as f:
            f.write("".join(f"{k}={v}\n" for k, v in kv.items()))

def main():
    hp = Path(__file__).parent / "upload_history.json"
    hist = json.loads(hp.read_text()) if hp.exists() else []
    n = max((int(h["id"].split("-")[1]) for h in hist), default=0) + 1
    if "--scheduled" in sys.argv and hist:
        last = datetime.fromisoformat(hist[-1]["uploaded_at"])
        hours = (datetime.now(timezone.utc) - last).total_seconds() / 3600
        need = float(os.environ.get("MIN_HOURS") or 20)
        if hours < need:
            print(f"前の投稿から {hours:.1f} 時間(必要 {need} 時間)")
            return out(skip="true", episode=n)
    out(skip="false", episode=n)

if __name__ == "__main__":
    main()
