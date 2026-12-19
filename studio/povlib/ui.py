# -*- coding: utf-8 -*-
"""UI overlay cho video 1080x1920: choice card, rule card, caption, HUD.

Toạ độ tính theo khung 1080x1920. Các hàm make_* trả về (layer_rgba, bbox):
- layer_rgba: ảnh RGBA đúng bằng vùng bbox (đã crop), không phải full frame.
- bbox = (x1, y1, x2, y2) trong hệ toạ độ 1080x1920.
Riêng make_hud_layer trả về widget RGBA kích thước cố định (_HUD_H, _HUD_W).
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"
_FONT_FILES = {
    "bold": "BeVietnamPro-Bold.ttf",
    "xbold": "BeVietnamPro-ExtraBold.ttf",
    "reg": "BeVietnamPro-Regular.ttf",
}

DARK = (11, 15, 20, 218)
WHITE = (255, 255, 255, 255)
GREY = (203, 213, 225, 255)
YELLOW = (255, 212, 0, 255)
RED = (255, 77, 79, 255)
TEAL = (47, 230, 200, 255)
ORANGE = (255, 159, 28, 255)


@lru_cache(maxsize=128)
def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / _FONT_FILES[weight]), int(size))


def _fit(draw: ImageDraw.ImageDraw, text: str, weight: str, size: int, max_width: float) -> ImageFont.FreeTypeFont:
    s = int(size)
    while s > 18:
        f = font(weight, s)
        if draw.textlength(text, font=f) <= max_width:
            return f
        s -= 2
    return font(weight, 18)


# --------------------------------------------------------------------------- #
# Composite
# --------------------------------------------------------------------------- #
def blend_rgba(frame: np.ndarray, rgba: np.ndarray, bbox: tuple[int, int, int, int]) -> None:
    """Alpha composite rgba (H,W,4) vào frame RGB (H,W,3) trong vùng bbox (in-place)."""
    x1, y1, x2, y2 = bbox
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(W, x2), min(H, y2)
    if x2 <= x1 or y2 <= y1:
        return
    ov = rgba[y1:y2, x1:x2].astype(np.float32)
    a = ov[..., 3:4] / 255.0
    dst = frame[y1:y2, x1:x2].astype(np.float32)
    out = ov[..., :3] * a + dst * (1.0 - a) + 0.5
    frame[y1:y2, x1:x2] = np.clip(out, 0, 255).astype(np.uint8)


# --------------------------------------------------------------------------- #
# Choice card A/B
# --------------------------------------------------------------------------- #
def make_choice_card(question: str, a: tuple[str, str], b: tuple[str, str]):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    qf = _fit(d, question, "bold", 44, 820)
    tw = d.textlength(question, font=qf)
    qx1, qx2 = 540 - tw / 2 - 44, 540 + tw / 2 + 44
    d.rounded_rectangle([qx1, 1118, qx2, 1190], radius=36, fill=DARK,
                        outline=(255, 255, 255, 60), width=2)
    d.text((540, 1153), question, font=qf, fill=WHITE, anchor="mm")

    y1, y2 = 1212, 1452
    gap = 24
    bw = (W - 48 * 2 - gap) / 2
    for i, (accent, (title, sub), letter) in enumerate([(RED, a, "A"), (TEAL, b, "B")]):
        x1 = 48 + i * (bw + gap)
        x2 = x1 + bw
        d.rounded_rectangle([x1, y1, x2, y2], radius=30, fill=DARK, outline=accent, width=6)
        cx, cy, r = x1 + 62, y1 + 62, 34
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=accent)
        d.text((cx, cy - 3), letter, font=font("xbold", 42), fill=(11, 15, 20, 255), anchor="mm")
        tf = _fit(d, title, "xbold", 58, bw - 80)
        d.text(((x1 + x2) / 2, y1 + 132), title, font=tf, fill=WHITE, anchor="mm")
        sf = _fit(d, sub, "reg", 30, bw - 70)
        d.text(((x1 + x2) / 2, y1 + 196), sub, font=sf, fill=GREY, anchor="mm")

    return np.array(img.crop((0, 1090, W, 1500))), (0, 1090, W, 1500)


# --------------------------------------------------------------------------- #
# Rule card
# --------------------------------------------------------------------------- #
def make_rule_card(header: str, lines: list[str], top_y: int = 286):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x1, x2 = 90, 990
    body_h = 30 + len(lines) * 74
    y2 = top_y + 96 + body_h
    d.rounded_rectangle([x1, top_y, x2, y2], radius=34, fill=DARK, outline=ORANGE, width=4)
    d.ellipse([x1 + 40, top_y + 34, x1 + 62, top_y + 56], fill=ORANGE)
    hf = _fit(d, header, "bold", 30, 760)
    d.text((x1 + 80, top_y + 45), header, font=hf, fill=ORANGE, anchor="lm")
    for i, line in enumerate(lines):
        cy = top_y + 120 + i * 74
        lf = _fit(d, line, "bold", 56, 820)
        d.text((540, cy), line, font=lf, fill=WHITE, anchor="mm")
    y1c, y2c = max(0, top_y - 12), min(H, y2 + 12)
    return np.array(img.crop((60, y1c, 1020, y2c))), (60, y1c, 1020, y2c)


# --------------------------------------------------------------------------- #
# Caption (2 dòng, 1 từ khoá vàng)
# --------------------------------------------------------------------------- #
def make_caption_layer(lines: list[list[tuple[str, bool]]], center_y: int = 1008,
                       size: int = 68, max_width: int = 980):
    """lines: list các dòng; mỗi dòng là list (text, is_highlight)."""
    lh = int(size * 1.24)
    pad = 70
    height = lh * len(lines) + pad * 2
    img = Image.new("RGBA", (W, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, segs in enumerate(lines):
        plain = "".join(t for t, _ in segs)
        f = _fit(d, plain, "xbold", size, max_width)
        total = sum(d.textlength(t, font=f) for t, _ in segs)
        x = 540 - total / 2
        cy = pad + lh * i + lh / 2
        for text, hl in segs:
            d.text((x, cy), text, font=f, fill=(YELLOW if hl else WHITE), anchor="lm",
                   stroke_width=8, stroke_fill=(0, 0, 0, 255))
            x += d.textlength(text, font=f)
    y1 = int(center_y - height / 2)
    arr = np.array(img)
    top = max(0, -y1)
    y1 = max(0, y1)
    y2 = min(H, y1 + arr.shape[0] - top)
    return np.ascontiguousarray(arr[top:top + (y2 - y1)]), (0, y1, W, y2)


# --------------------------------------------------------------------------- #
# HUD (đồng hồ đếm ngược + pin) — vẽ động mỗi frame
# --------------------------------------------------------------------------- #
_HUD_W, _HUD_H = 470, 200


def make_hud_layer(label: str, timer_text: str, battery_text: str,
                   battery_pct: float = 12.0) -> np.ndarray:
    """Trả về widget HUD RGBA kích thước (_HUD_H, _HUD_W, 4)."""
    img = Image.new("RGBA", (_HUD_W, _HUD_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Pill 1: đồng hồ
    w1, h1 = 430, 92
    d.rounded_rectangle([0, 0, w1, h1], radius=46, fill=DARK,
                        outline=(47, 230, 200, 150), width=3)
    cx, cy, r = 54, h1 / 2, 26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=WHITE, width=4)
    d.line([cx, cy - 16, cx, cy], fill=WHITE, width=4)
    d.line([cx, cy, cx + 11, cy + 5], fill=WHITE, width=4)
    d.text((98, 30), label, font=font("bold", 22), fill=TEAL, anchor="lm")
    d.text((98, 62), timer_text, font=font("xbold", 40), fill=WHITE, anchor="lm")

    # Pill 2: pin
    y2 = h1 + 16
    w2, h2 = 250, 64
    d.rounded_rectangle([0, y2, w2, y2 + h2], radius=32, fill=DARK,
                        outline=(255, 255, 255, 55), width=2)
    # pin icon
    bx1, bx2, by1, by2 = 22, 54, y2 + 22, y2 + 42
    d.rounded_rectangle([bx1, by1, bx2, by2], radius=5, outline=WHITE, width=3)
    d.rectangle([bx2 + 2, y2 + 28, bx2 + 6, y2 + 36], fill=WHITE)
    fw = max(2, int((bx2 - bx1 - 6) * max(0.0, min(1.0, battery_pct / 100.0))))
    d.rectangle([bx1 + 4, by1 + 4, bx1 + 4 + fw, by2 - 4], fill=ORANGE)
    d.text((68, y2 + h2 / 2), battery_text, font=font("bold", 28), fill=WHITE, anchor="lm")

    return np.array(img)


def draw_hud(frame: np.ndarray, x: int, y: int, label: str, timer_text: str,
             battery_text: str, battery_pct: float = 12.0) -> None:
    arr = make_hud_layer(label, timer_text, battery_text, battery_pct)
    # composite vào frame tại (x, y): vùng nhỏ — dùng numpy trực tiếp
    x2, y2b = min(W, x + _HUD_W), min(H, y + _HUD_H)
    if x2 <= x or y2b <= y:
        return
    ov = arr[: y2b - y, : x2 - x].astype(np.float32)
    a = ov[..., 3:4] / 255.0
    dst = frame[y:y2b, x:x2].astype(np.float32)
    frame[y:y2b, x:x2] = np.clip(ov[..., :3] * a + dst * (1.0 - a) + 0.5, 0, 255).astype(np.uint8)
