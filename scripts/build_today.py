"""產出睡眠畫面。

  python scripts/build_today.py --out site                 今天的圖（台灣時間 06:00 換日），四種尺寸，加 series.json 與 index.html
  python scripts/build_today.py --out site --date 2026-12-19
  python scripts/build_today.py --out /tmp/x --all-days    每一天 × 每種尺寸都產一張，排不下就失敗
"""
import argparse
import json
import shutil
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eink_daily.daily_strength import LayoutError, render  # noqa: E402

SIZES = [(480, 800), (528, 792), (540, 960), (552, 768)]
DAYS = ROOT / "series/daily-strength/zh/days.json"
CHANGE_HOUR = 6


def showing_date(now_taipei):
    """台灣時間 06:00 換日：影片 06:00 公開，之前仍顯示前一天，QR 才不會連到未公開的影片。"""
    return now_taipei - timedelta(hours=CHANGE_HOUR)


def load_days():
    days = json.loads(DAYS.read_text(encoding="utf-8"))
    return {k: dict(v, month=k[:2]) for k, v in days.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--date", help="YYYY-MM-DD；預設依台灣時間 06:00 換日")
    ap.add_argument("--all-days", action="store_true")
    a = ap.parse_args()
    days = load_days()

    if a.all_days:
        failed = []
        for key, day in days.items():
            for w, h in SIZES:
                try:
                    img = render(day, w, h)
                except LayoutError as e:
                    failed.append(str(e))
                    continue
                out = a.out / f"{w}x{h}" / f"{key}.bmp"
                out.parent.mkdir(parents=True, exist_ok=True)
                img.save(out)
        print(f"{len(days)} days x {len(SIZES)} sizes, {len(failed)} failed")
        if failed:
            print("\n".join(failed), file=sys.stderr)
            sys.exit(1)
        return

    today = datetime.fromisoformat(a.date) if a.date else showing_date(datetime.now(ZoneInfo("Asia/Taipei")))
    key = today.strftime("%m%d")
    if key not in days:
        sys.exit(f"no entry for {key} in {DAYS.relative_to(ROOT)}")
    base = a.out / "daily-strength/zh"
    for w, h in SIZES:
        out = base / f"{w}x{h}" / "today.bmp"
        out.parent.mkdir(parents=True, exist_ok=True)
        render(days[key], w, h).save(out)
    render(days[key], 480, 800).convert("L").save(base / "today-preview.png")
    shutil.copy(ROOT / "series.json", a.out / "series.json")
    shutil.copy(ROOT / "site-index.html", a.out / "index.html")
    (a.out / "build.json").write_text(json.dumps({"date": today.strftime("%Y-%m-%d"), "key": key}) + "\n")
    print(f"{today:%Y-%m-%d} ({key}) → {a.out}")


if __name__ == "__main__":
    main()
