"""直排排版的基本元件：字型載入、分欄、單字繪製。

台灣標點習慣：、。，．：；！？ 置中於字格；括號、引號、破折號、刪節號轉 90 度。
"""
from PIL import Image, ImageDraw, ImageFont

# 不能放在欄首的標點：寫到欄尾時懸掛在上一欄
HANG = set("、。，．：；！？」』）》")
# 直排時要轉 90 度的標點
ROTATE = set("「」『』（）《》〈〉【】—…⋯～")

REGULAR, BOLD = 500, 700


def load(path, size, bold=False):
    """載入可變字重字型並設定字重；字型不是可變字型時直接報錯，不要默默用預設字重。"""
    font = ImageFont.truetype(str(path), size, layout_engine=ImageFont.Layout.BASIC)  # 固定排版引擎，Linux 有 raqm 時輸出才一致
    font.set_variation_by_axes([BOLD if bold else REGULAR])
    return font


def wrap_columns(text, per_col):
    """一段文字切成每欄 per_col 字；欄首不出現標點（懸掛到上一欄尾，該欄可多一字）。"""
    if per_col < 1:
        raise ValueError("per_col must be at least 1")
    cols, cur = [], ""
    for ch in text:
        if len(cur) >= per_col:
            if ch in HANG:
                cur += ch
                continue
            cols.append(cur)
            cur = ""
        cur += ch
    if cur:
        cols.append(cur)
    return cols


def draw_char(img, x, y, ch, font, size):
    """在左上角 (x, y)、size×size 的字格裡畫一個字。"""
    d = ImageDraw.Draw(img)
    if ch in ROTATE:
        tile = Image.new("L", (size * 2, size * 2), 255)
        td = ImageDraw.Draw(tile)
        bb = td.textbbox((0, 0), ch, font=font)
        cx = (size * 2 - (bb[2] - bb[0])) / 2 - bb[0]
        cy = (size * 2 - (bb[3] - bb[1])) / 2 - bb[1]
        td.text((cx, cy), ch, font=font, fill=0)
        tile = tile.rotate(-90)
        box = (x - size // 2, y - size // 2, x + size * 3 // 2, y + size * 3 // 2)
        mask = tile.point(lambda p: 255 if p < 255 else 0)
        img.paste(Image.composite(tile, img.crop(box), mask), box[:2])
        return
    bb = d.textbbox((0, 0), ch, font=font)
    gw, gh = bb[2] - bb[0], bb[3] - bb[1]
    d.text((x + (size - gw) / 2 - bb[0], y + (size - gh) / 2 - bb[1]), ch, font=font, fill=0)
