import re
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eink_daily.daily_strength import LayoutError, render  # noqa: E402
from eink_daily.vertical import wrap_columns  # noqa: E402
from scripts.build_today import SIZES, load_days  # noqa: E402

DAYS = load_days()


def blank(img, box):
    """box 範圍內全是白色。"""
    return img.convert("L").crop(box).getextrema()[0] == 255


def test_golden_1219_matches_approved_sample():
    got = render(DAYS["1219"], 480, 800).convert("L")
    want = Image.open(ROOT / "tests/golden/1219-480x800.bmp").convert("L")
    assert ImageChops.difference(got, want).getbbox() is None


def test_wrap_columns_hangs_punctuation():
    assert wrap_columns("一二三，四", 3) == ["一二三，", "四"]
    assert wrap_columns("一二三四五", 2) == ["一二", "三四", "五"]
    with pytest.raises(ValueError):
        wrap_columns("一", 0)


def test_days_json_shape():
    assert len(DAYS) >= 273
    for key, d in DAYS.items():
        assert len(key) == 4 and key.isdigit()
        assert d["date"].endswith("日") and d["ref"] and d["verse"]
        assert re.fullmatch(r"[A-Za-z0-9_-]{11}", d["youtube"]), key


def test_layout_error_when_verse_cannot_fit():
    day = dict(DAYS["1219"], verse="長" * 400)
    with pytest.raises(LayoutError):
        render(day, 480, 800)


@pytest.mark.parametrize("w,h", SIZES)
def test_every_day_fits_with_clean_margins(w, h):
    edge = 8  # 署名行置中於 QR 下方，離左邊約 9 px
    for key, day in DAYS.items():
        img = render(day, w, h)
        assert img.size == (w, h) and img.mode == "1"
        L = img.layout
        assert L["verse_size"] >= 22, key
        # 四邊留白
        for box in [(0, 0, w, edge), (0, h - edge, w, h), (0, 0, edge, h), (w - edge, 0, w, h)]:
            assert blank(img, box), f"{key} {w}x{h} edge {box}"
        # QR 右邊與上方到經文之間的區塊乾淨（文字沒壓到 QR）
        qx0, qy0, qx1, qy1 = L["qr_box"]
        assert L["text_left"] >= qx1, f"{key} {w}x{h} text overlaps QR"
        assert blank(img, (qx1 + 1, qy0, L["text_left"] - 1, qy1)), f"{key} {w}x{h} gap beside QR"
        assert L["text_bottom"] <= h - round(34 * min(w / 480, h / 800)), f"{key} {w}x{h} text below bottom"


def test_day_changes_at_six_taipei():
    from datetime import datetime
    from zoneinfo import ZoneInfo

    from scripts.build_today import showing_date

    tz = ZoneInfo("Asia/Taipei")
    assert showing_date(datetime(2026, 12, 20, 5, 59, tzinfo=tz)).strftime("%m%d") == "1219"
    assert showing_date(datetime(2026, 12, 20, 6, 0, tzinfo=tz)).strftime("%m%d") == "1220"
    assert showing_date(datetime(2027, 1, 1, 3, 0, tzinfo=tz)).strftime("%m%d") == "1231"
