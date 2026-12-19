"""每日得力一分鐘：當月聖經植物＋直排經文＋當天影片 QR code。

版面以 480×800 為基準設計，其他尺寸依比例縮放。
"""
import io
from functools import lru_cache
from pathlib import Path

import segno
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from .vertical import draw_char, load, wrap_columns

ROOT = Path(__file__).resolve().parent.parent
SERIES_DIR = ROOT / "series/daily-strength/zh"
FONT = ROOT / "fonts/NotoSerifTC.ttf"
CHANNEL = "https://www.youtube.com/@jacobmeiTW"
BASE_W, BASE_H = 480, 800
THRESHOLD = 170  # 文字轉黑白的閾值：128 會讓明體細橫筆斷掉


class LayoutError(Exception):
    """經文在這個尺寸排不下。"""


@lru_cache(maxsize=None)
def _plant_source(month):
    """讀當月插畫，裁出植物本體並把紙色拉白（每月只做一次）。"""
    im = Image.open(SERIES_DIR / f"plants/{month}.jpg").convert("L")
    paper = sorted(im.crop((0, im.height - 200, im.width, im.height)).get_flattened_data())[im.width * 100]
    # 只算真正的墨色（去掉紙紋與淡陰影），中值濾波去掉零星雜點
    mask = im.point(lambda p: 255 if p < paper - 45 else 0).filter(ImageFilter.MedianFilter(9))
    l, t, r, b = mask.getbbox()
    pad = 20
    im = im.crop((max(0, l - pad), max(0, t - pad), min(im.width, r + pad), min(im.height, b + pad)))
    im = im.point(lambda p: 255 if p >= paper - 16 else int(p * 255 / (paper - 16)))
    im = ImageOps.autocontrast(im, cutoff=1)
    return im.point(lambda v: int(255 * (v / 255) ** 1.8))  # 中間調壓深，淡線條才不會被抖掉


def plant(month, box_w, box_h):
    im = _plant_source(month).copy()
    im.thumbnail((box_w, box_h), Image.LANCZOS)
    return im.convert("1").convert("L")  # Floyd–Steinberg 抖動


def qr(url, scale):
    buf = io.BytesIO()
    segno.make(url, error="m", micro=False).save(buf, kind="png", scale=scale, border=2)
    buf.seek(0)
    return Image.open(buf).convert("L")


def geometry(width, height):
    """依尺寸算出版面常數；480×800 時與原型完全相同。"""
    s = min(width / BASE_W, height / BASE_H)
    px = lambda v: max(1, round(v * s))
    return {
        "s": s,
        "margin": px(30),
        "bottom": px(34),
        "plant_max": px(330),
        "plant_min": px(240),
        "plant_step": px(20),
        "plant_w": width - px(100),
        "qr_scale": max(4, int(4 * s + 0.5)),  # round() 遇 .5 取偶數，540×960 會變回 4
        "qr_x": px(26),
        "qr_bottom": px(30) + px(40),
        "qr_gap": px(24),
        "head": px(20),
        "small": px(15),
        "verse_max": px(36),
        "verse_min": px(22),
        "verse_ok": px(28),
    }


def render(day, width=BASE_W, height=BASE_H):
    """day：{"month", "date", "ref", "verse", "youtube"}。回傳 1-bit Image；排不下時 raise LayoutError。"""
    g = geometry(width, height)
    url = f"https://youtu.be/{day['youtube']}" if day.get("youtube") else CHANNEL
    date, ref, verse = day["date"], day["ref"], day["verse"]

    img = Image.new("L", (width, height), 255)
    q = qr(url, g["qr_scale"])
    qx, qy = g["qr_x"], height - g["qr_bottom"] - q.height
    right, left_limit = width - g["margin"], qx + q.width + g["qr_gap"]
    head = g["head"]
    head_len = len(date) + 1 + len(ref)

    def fit(top):
        col_h = height - g["bottom"] - top
        nh = 1 if head_len * head <= col_h else 2
        for vs in range(g["verse_max"], g["verse_min"] - 1, -1):
            # 欄尾懸掛的標點不能超出底邊：放不下時每欄少排一字再試，仍不行才縮小字級
            for per_col in (col_h // vs, col_h // vs - 1):
                if per_col < 1:
                    continue
                cols = wrap_columns(verse, per_col)
                if max(len(c) for c in cols) * vs > col_h:
                    continue
                w = nh * head + (nh - 1) * 4 + int(head * 0.9) + len(cols) * vs + (len(cols) - 1) * int(vs * 0.5)
                if right - w >= left_limit:
                    return vs, cols
        return None

    # 植物：經文長的日子把圖縮小，讓經文至少 verse_ok
    chosen = None
    for ph in range(g["plant_max"], g["plant_min"] - 1, -g["plant_step"]):
        p = plant(day["month"], g["plant_w"], ph)
        top = g["margin"] + p.height + g["margin"]
        got = fit(top)
        if got:
            chosen = (p, top, got)
            if got[0] >= g["verse_ok"]:
                break
    if chosen is None:
        raise LayoutError(f"{day['date']} {width}x{height}: verse does not fit")
    p, top, (vs, cols) = chosen
    img.paste(p, ((width - p.width) // 2, g["margin"]))

    # 左下：QR 與署名
    img.paste(q, (qx, qy))
    d = ImageDraw.Draw(img)
    small = load(FONT, g["small"])
    cap = "掃描看今天的影片" if url != CHANNEL else "掃描看每日得力一分鐘"
    for text, dy in ((cap, 4), ("梅媽媽　每日得力一分鐘", 24)):
        d.text((qx + q.width // 2, qy + q.height + round(dy * g["s"])), text, font=small, fill=0, anchor="ma")

    # 右下：直排經文，出處欄在最右
    col_h = height - g["bottom"] - top
    hf = load(FONT, head)
    x = right - head
    heads = [date + "　" + ref] if head_len * head <= col_h else [date, "　" + ref]
    for i, hcol in enumerate(heads):
        if len(hcol) * head > col_h:
            raise LayoutError(f"{day['date']} {width}x{height}: reference column too long")
        if i:
            x -= head + 4
        y = top
        for ch in hcol:
            draw_char(img, x, y, ch, hf, head)
            y += head
    x -= int(head * 0.9)
    vf = load(FONT, vs, True)
    for col in cols:
        x -= vs
        y = top
        for ch in col:
            draw_char(img, x, y, ch, vf, vs)
            y += vs
        x -= int(vs * 0.5)
    out = img.point(lambda v: 0 if v < THRESHOLD else 255).convert("1", dither=Image.Dither.NONE)
    out.layout = {"verse_size": vs, "plant_h": p.height, "qr_box": (qx, qy, qx + q.width, qy + q.height),
                  "text_left": x + int(vs * 0.5), "text_bottom": top + max(len(c) for c in cols) * vs}
    return out
