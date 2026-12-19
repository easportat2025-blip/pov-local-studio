# -*- coding: utf-8 -*-
"""
Tạo overlay PNG trong suốt 1080x1920 cho kênh 3D POV Story.
Chạy:  python generate_overlays.py
Yêu cầu: Pillow (pip install pillow) + font Segoe UI trên Windows.
Muốn đổi chữ: sửa các hằng ở mục CONFIG rồi chạy lại.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
S = 2  # supersample để viền mượt
W, H = 1080 * S, 1920 * S

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"

# ---------- CONFIG ----------
DARK = (11, 15, 20, 218)
WHITE = (255, 255, 255, 255)
GREY = (203, 213, 225, 255)
YELLOW = (255, 212, 0, 255)
RED = (255, 77, 79, 255)
TEAL = (47, 230, 200, 255)
ORANGE = (255, 159, 28, 255)

RULE_CARD = {
    "header": "TIN NHẮN TỪ SỐ LẠ",
    "lines": ["ĐỪNG MỞ CỬA CĂN 402", "SAU 2:47 SÁNG"],
    "top_y": 330,          # mép trên card (px gốc 1080x1920)
}

HUD = {
    "top_y": 300,
    "left_x": 56,
    "timer_label": "CÒN LẠI",
    "timer_value": "10:00",
    "battery": "PIN 12%",
}

CAPTION_SAMPLE = {
    "center_y": 1010,
    "line1": "Nước đã ngập",
    "line2_prefix": "tới ",
    "line2_keyword": "ĐẦU GỐI",
    "size": 72,
}

CHOICE_CARDS = [
    {
        "file": "choice-card-ab.png",
        "question": "BẠN CHỌN A HAY B?",
        "a_title": "LỰA CHỌN A", "a_sub": "Mô tả ngắn",
        "b_title": "LỰA CHỌN B", "b_sub": "Mô tả ngắn",
    },
    {
        "file": "choice-card-example-p1.png",
        "question": "BẠN CHỌN A HAY B?",
        "a_title": "QUAY LẠI", "a_sub": "Tìm mẹ",
        "b_title": "BƠI RA", "b_sub": "Chỗ ánh đèn",
    },
]
# ----------------------------


def f(path, size):
    return ImageFont.truetype(path, int(size * S))


def box(x1, y1, x2, y2):
    return [int(x1 * S), int(y1 * S), int(x2 * S), int(y2 * S)]


def new_canvas():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def save(img, name):
    img = img.resize((1080, 1920), Image.LANCZOS)
    p = OUT / name
    img.save(p, "PNG")
    print("saved", p.name)


def make_choice_card(cfg):
    img = new_canvas()
    d = ImageDraw.Draw(img)

    # Tiêu đề câu hỏi
    qf = f(FONT_BOLD, 46)
    q = cfg["question"]
    tw = d.textlength(q, font=qf) / S
    qx1, qx2 = 540 - tw / 2 - 40, 540 + tw / 2 + 40
    d.rounded_rectangle(box(qx1, 1128, qx2, 1200), radius=int(36 * S),
                        fill=DARK, outline=(255, 255, 255, 60), width=int(2 * S))
    d.text((540 * S, 1164 * S), q, font=qf, fill=WHITE, anchor="mm")

    # Hai box A/B
    y1, y2 = 1222, 1462
    gap = 24
    bw = (1080 - 48 * 2 - gap) / 2
    for i, (accent, title, sub, letter) in enumerate([
        (RED, cfg["a_title"], cfg["a_sub"], "A"),
        (TEAL, cfg["b_title"], cfg["b_sub"], "B"),
    ]):
        x1 = 48 + i * (bw + gap)
        x2 = x1 + bw
        d.rounded_rectangle(box(x1, y1, x2, y2), radius=int(30 * S),
                            fill=DARK, outline=accent, width=int(6 * S))
        # Badge chữ A/B
        cx, cy, r = x1 + 62, y1 + 62, 34
        d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=accent)
        d.text((cx * S, (cy - 3) * S), letter, font=f(FONT_BOLD, 44),
               fill=(11, 15, 20, 255), anchor="mm")
        # Tên lựa chọn
        d.text(((x1 + x2) / 2 * S, (y1 + 128) * S), title,
               font=f(FONT_BOLD, 58), fill=WHITE, anchor="mm")
        # Mô tả phụ
        d.text(((x1 + x2) / 2 * S, (y1 + 190) * S), sub,
               font=f(FONT_REG, 32), fill=GREY, anchor="mm")
    save(img, cfg["file"])


def make_rule_card():
    img = new_canvas()
    d = ImageDraw.Draw(img)
    top = RULE_CARD["top_y"]
    x1, x2 = 90, 990
    header = RULE_CARD["header"]
    lines = RULE_CARD["lines"]
    # Ước lượng chiều cao
    body_h = 30 + len(lines) * 74
    y2 = top + 96 + body_h + 24
    d.rounded_rectangle(box(x1, top, x2, y2), radius=int(34 * S),
                        fill=DARK, outline=ORANGE, width=int(4 * S))
    # Header
    d.ellipse(box(x1 + 40, top + 34, x1 + 62, top + 56), fill=ORANGE)
    d.text(((x1 + 80) * S, (top + 45) * S), header, font=f(FONT_BOLD, 32),
           fill=ORANGE, anchor="lm")
    # Body
    for i, line in enumerate(lines):
        cy = top + 120 + i * 74
        d.text((540 * S, cy * S), line, font=f(FONT_BOLD, 58),
               fill=WHITE, anchor="mm")
    save(img, "rule-card.png")


def make_hud():
    img = new_canvas()
    d = ImageDraw.Draw(img)
    x, y = HUD["left_x"], HUD["top_y"]

    # Pill 1: đồng hồ đếm ngược
    w1, h1 = 430, 92
    d.rounded_rectangle(box(x, y, x + w1, y + h1), radius=int(46 * S),
                        fill=DARK, outline=(47, 230, 200, 150), width=int(3 * S))
    # icon đồng hồ
    cx, cy, r = x + 54, y + h1 / 2, 26
    d.ellipse(box(cx - r, cy - r, cx + r, cy + r), outline=WHITE, width=int(4 * S))
    d.line(box(cx, cy - 16, cx, cy, )[:4], fill=WHITE, width=int(4 * S))
    # text
    d.text(((x + 98) * S, (y + 30) * S), HUD["timer_label"], font=f(FONT_BOLD, 22),
           fill=TEAL, anchor="lm")
    d.text(((x + 98) * S, (y + 62) * S), HUD["timer_value"], font=f(FONT_BOLD, 40),
           fill=WHITE, anchor="lm")

    # Pill 2: pin
    y2 = y + h1 + 16
    w2, h2 = 250, 64
    d.rounded_rectangle(box(x, y2, x + w2, y2 + h2), radius=int(32 * S),
                        fill=DARK, outline=(255, 255, 255, 55), width=int(2 * S))
    d.ellipse(box(x + 28, y2 + 24, x + 44, y2 + 40), fill=ORANGE)
    d.text(((x + 62) * S, (y2 + h2 / 2) * S), HUD["battery"], font=f(FONT_BOLD, 30),
           fill=WHITE, anchor="lm")
    save(img, "hud-counter.png")


def make_caption_sample():
    img = new_canvas()
    d = ImageDraw.Draw(img)
    c = CAPTION_SAMPLE
    size = c["size"]
    font = f(FONT_BOLD, size)
    cy = c["center_y"]
    # line 1
    d.text((540 * S, cy * S), c["line1"], font=font, fill=WHITE, anchor="mm",
           stroke_width=int(10 * S), stroke_fill=(0, 0, 0, 255))
    # line 2: prefix trắng + keyword vàng (cùng dòng)
    f2 = f(FONT_BOLD, size)
    w_pre = d.textlength(c["line2_prefix"], font=f2) / S
    w_key = d.textlength(c["line2_keyword"], font=f2) / S
    total = w_pre + w_key
    start = 540 - total / 2
    y2 = cy + size + 18
    d.text((start * S, y2 * S), c["line2_prefix"], font=f2, fill=WHITE, anchor="lm",
           stroke_width=int(10 * S), stroke_fill=(0, 0, 0, 255))
    d.text(((start + w_pre) * S, y2 * S), c["line2_keyword"], font=f2, fill=YELLOW,
           anchor="lm", stroke_width=int(10 * S), stroke_fill=(0, 0, 0, 255))
    save(img, "caption-sample.png")


if __name__ == "__main__":
    for cfg in CHOICE_CARDS:
        make_choice_card(cfg)
    make_rule_card()
    make_hud()
    make_caption_sample()
    print("DONE")
