"""從每日得力一分鐘的製作資料匯出 days.json（本機執行，來源不在這個 repo）。

用法：
  python scripts/export_days.py --days-dir <每日靈修資料夾> --youtube-dir <含 <日期>/youtube.json 的資料夾>
      [--youtube-extra extra.json] [--out series/daily-strength/zh/days.json]

每天一筆，以「月日」（MMDD）為鍵，逐年循環使用：
  {"date": "十二月十九日", "ref": "以賽亞書第四十章十一節", "verse": "…", "youtube": "影片 ID"}
"""
import argparse
import json
import re
import sys
from pathlib import Path


def extract(day):
    """day.json → (日期, 出處, 經文)。標題格式是「十二月十九日，以賽亞書第四十章十一節。」"""
    title = day["narration"][0]["text"].rstrip("。")
    date, sep, ref = title.partition("，")
    if not sep or not re.fullmatch(r"[一二三四五六七八九十]+月[一二三四五六七八九十]+日", date) or not ref:
        raise ValueError(f"unexpected title: {title!r}")
    verse = "".join(s["text"].replace("\n", "") for s in day["screens"] if s["role"] == "verse")
    if not verse:
        raise ValueError(f"no verse: {title!r}")
    return date, ref, verse


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days-dir", required=True, type=Path)
    ap.add_argument("--youtube-dir", required=True, type=Path)
    ap.add_argument("--youtube-extra", type=Path, help="JSON：YYYYMMDD → 影片 ID（補沒有 youtube.json 的日子）")
    ap.add_argument("--out", type=Path, default=Path("series/daily-strength/zh/days.json"))
    a = ap.parse_args()
    extra = json.loads(a.youtube_extra.read_text()) if a.youtube_extra else {}
    days, errors = {}, []
    for d in sorted(p for p in a.days_dir.iterdir() if re.fullmatch(r"\d{8}", p.name)):
        try:
            date, ref, verse = extract(json.loads((d / "day.json").read_text(encoding="utf-8")))
        except (ValueError, KeyError, IndexError, FileNotFoundError) as e:
            errors.append(f"{d.name}: {e}")
            continue
        yt = a.youtube_dir / d.name / "youtube.json"
        vid = json.loads(yt.read_text())["id"] if yt.exists() else extra.get(d.name)
        if not vid or not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
            errors.append(f"{d.name}: missing or malformed YouTube id {vid!r}")
        key = d.name[4:]
        if key in days:
            errors.append(f"{d.name}: duplicate MMDD {key}")
        days[key] = {"date": date, "ref": ref, "verse": verse, "youtube": vid}
    if errors:
        print("\n".join(errors), file=sys.stderr)
        sys.exit(1)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(dict(sorted(days.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(days)} days → {a.out}")


if __name__ == "__main__":
    main()
