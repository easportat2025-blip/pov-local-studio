# -*- coding: utf-8 -*-
"""8 scene painter cho Pod 1 — "Lũ quét miền Trung" (tập 1).

Mỗi painter trả về dict: {"base": RGB uint8 (oh,ow,3), "fxs": [...], "cam": {...}}
- base: ảnh nền khung thiết kế 1080x1920 @ FRAME_SCALE=1.18 + lề overscan MARGIN=150px mỗi phía
  (Art.finalize() tự thêm), đã gồm bàn tay POV + ánh sáng tĩnh + vignette.
- fxs: các layer additive (mưa, nước lấp lánh, đèn nhấp nháy, sét...); xem cấu trúc ở _rain_fx().
- cam: cấu hình camera mặc định (zoom/pan/tilt/shake/bob/ease).
"""
from __future__ import annotations

import math

import numpy as np
from PIL import ImageFont

from . import art as A
from .art import (Art, W, H, _rgba, cone_layer, radial_layer, rain_layer, shimmer_layer)

SCENE_VERSION = 4
FONT_DIR = A.FONT_DIR
_FONT_FILE = {"bold": "BeVietnamPro-Bold.ttf", "xbold": "BeVietnamPro-ExtraBold.ttf", "reg": "BeVietnamPro-Regular.ttf"}


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _rain_fx(seed=1, density=1.0, speed=2500.0, alpha=0.8, angle=14.0,
             color=(170, 200, 225), drift=-110.0, layers=1):
    fxs = []
    for i in range(layers):
        layer = rain_layer(seed=seed + 37 * i, density=density * (1.0 if i == 0 else 0.55),
                           angle_deg=angle + 2.5 * i, color=color, peak=0.62)
        fxs.append({
            "name": f"rain{i}",
            "layer": layer,
            "alpha": alpha * (1.0 if i == 0 else 0.62),
            "motion": (drift * (1.0 if i == 0 else 0.62), speed * (1.0 if i == 0 else 0.65)),
            "mod": ("steady",),
        })
    return fxs


def _lightning_fx(times, decay=7.0, color=(150, 180, 225), alpha=0.55):
    layer = np.empty((H, W, 3), dtype=np.uint8)
    layer[...] = color
    return [{"name": "lightning", "layer": layer, "alpha": alpha, "motion": None,
             "mod": ("flash", list(times), decay)}]


def _grad_box(a: Art, x1, y1, x2, y2, top, bot, steps=26):
    for i in range(steps):
        t = i / (steps - 1)
        c = tuple(int(top[k] * (1 - t) + bot[k] * t) for k in range(3))
        ya = y1 + (y2 - y1) * i / steps
        yb = y1 + (y2 - y1) * (i + 1) / steps + 0.7
        a.rect(x1, ya, x2, min(y2, yb), fill=_rgba(c))


def _segments_text(a: Art, cx, y, segments, size, weight="bold", stroke=0):
    """Vẽ 1 dòng nhiều màu canh giữa: segments = [(text, (r,g,b)), ...]."""
    fs = int(size * a.k)
    f = ImageFont.truetype(str(FONT_DIR / _FONT_FILE[weight]), fs)
    widths = [a.d.textlength(t, font=f) / a.k for t, _ in segments]
    total = sum(widths)
    x = cx - total / 2
    for (t, col), w in zip(segments, widths):
        a.d.text((x * a.k, y * a.k), t, font=f, fill=_rgba(col), anchor="lm",
                 stroke_width=int(stroke * a.k), stroke_fill=(0, 0, 0, 255))
        x += w


def _ripples(a: Art, rng, x1, x2, y1, y2, n=26, color=(140, 165, 160, 46), wmax=230, width=3):
    for _ in range(n):
        cy = rng.uniform(y1, y2)
        cx = rng.uniform(x1, x2)
        w = rng.uniform(wmax * 0.25, wmax) * (0.55 + 0.75 * (cy - y1) / max(1.0, y2 - y1))
        h = w * rng.uniform(0.10, 0.17)
        a.arc(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 196, 344, fill=color, width=width)


def _window(a: Art, x1, y1, x2, y2, top=(72, 110, 136), bot=(28, 58, 78),
            frame=(20, 26, 30), fw=20, broken=None, seed=3, mullion=True):
    a.rect(x1 - fw, y1 - fw, x2 + fw, y2 + fw, fill=_rgba(frame))
    _grad_box(a, x1, y1, x2, y2, top, bot)
    rng = np.random.default_rng(seed)
    for _ in range(26):
        rx = rng.uniform(x1 + 8, x2 - 8)
        ry = rng.uniform(y1, y2 - 40)
        ln = rng.uniform(30, 90)
        a.line([(rx, ry), (rx - ln * 0.16, ry + ln)], (190, 215, 232, 70), width=rng.uniform(1.4, 2.4))
    if mullion:
        mx = (x1 + x2) / 2
        my = (y1 + y2) / 2
        a.rect(mx - 8, y1, mx + 8, y2, fill=_rgba(frame))
        a.rect(x1, my - 8, x2, my + 8, fill=_rgba(frame))
    if broken:
        bx, by, s = broken
        pts = [(bx, by), (bx + s * 0.55, by + s * 0.30), (bx + s * 0.30, by + s * 0.62),
               (bx + s * 0.9, by + s * 0.85), (bx, by + s), (bx - s * 0.35, by + s * 0.55)]
        a.poly(pts, fill=_rgba((10, 16, 20)))
        a.line(pts[:4], (150, 185, 205, 90), width=3)
    a.rect(x1 - fw, y2 + fw - 6, x2 + fw + 8, y2 + fw + 12, fill=_rgba((14, 20, 24)))  # bệ cửa sổ


# --------------------------------------------------------------------------- #
# SCENE 1 — Nhìn xuống nước ngập tới đầu gối
# --------------------------------------------------------------------------- #
def flood_look_down(**kw):
    a = Art(gradient=[(0.0, (14, 24, 30)), (0.25, (25, 35, 39)), (0.295, (31, 39, 39)),
                      (0.325, (42, 47, 41)), (0.62, (26, 40, 40)), (1.0, (9, 21, 25))])
    rng = np.random.default_rng(11)

    # Tường + chân tường
    a.rect(0, 0, W, 548, fill=(22, 31, 36, 70))
    _window(a, 96, 112, 520, 436, broken=(96, 436, 150), seed=5)
    a.rect(0, 548, W, 574, fill=_rgba((44, 55, 57)))
    a.rect(0, 574, W, 600, fill=_rgba((10, 16, 18)))

    # Mặt nước: gợn sóng + vật trôi
    _ripples(a, rng, 40, W - 40, 660, 1780, n=34)
    # ghế nhựa chìm một nửa (trái)
    a.line([(118, 1210), (150, 1420)], _rgba((58, 64, 62)), width=16)
    a.line([(268, 1196), (250, 1408)], _rgba((50, 56, 55)), width=16)
    a.rrect(84, 1180, 300, 1232, 18, fill=_rgba((72, 78, 74)), outline=_rgba((100, 106, 100), 120), width=5)
    # chậu nhựa đỏ trôi (phải)
    a.ellipse(720, 980, 910, 1036, outline=_rgba((150, 76, 62)), width=13)
    a.arc(720, 980, 910, 1036, 10, 170, fill=_rgba((190, 100, 80), 160), width=6)
    # lá cây trôi
    for (lx, ly, rot) in [(600, 1300, 20), (430, 1580, -30), (880, 1460, 40), (220, 880, 10)]:
        a.ellipse(lx - 34, ly - 10, lx + 34, ly + 10, fill=_rgba((44, 60, 42)), outline=_rgba((80, 96, 64), 140), width=3)

    # Vệt phản chiếu cửa sổ trên mặt nước (vẽ chìm)
    a.glow(308, 1040, 120, 470, (60, 104, 130), 0.42, power=1.7)
    a.glow(308, 760, 60, 160, (90, 140, 168), 0.30, power=1.8)

    # Vùng sáng đèn pin rọi xuống nước
    a.glow(360, 1130, 310, 180, (255, 196, 120), 0.30, power=1.9)

    # Bàn tay + đèn pin
    lx, ly = A.draw_hand_flashlight(a)
    base = a.finalize(vignette=0.55, bottom_fade=0.18)

    fxs = _rain_fx(seed=21, density=0.55, speed=2300, alpha=0.42, drift=-80)
    fxs.append({"name": "window_col", "layer": radial_layer(308, 1040, 130, 480, (70, 120, 150), 0.34, power=1.8),
                "alpha": 1.0, "motion": None, "mod": ("flicker", 1.2, 0.10)})
    fxs.append({"name": "water_shimmer", "layer": shimmer_layer(seed=3, y1=640, y2=1820, color=(120, 170, 185),
                                                                 peak=0.5, n=58), "alpha": 1.0,
                "motion": (18.0, 46.0), "mod": ("steady",)})
    fxs.append({"name": "beam", "layer": cone_layer(lx, ly, 352, 1128, 26, 205, (255, 208, 130), 0.55, power=1.35),
                "alpha": 1.0, "motion": None, "mod": ("pulse", 0.35, 0.86, 1.0)})
    cam = {"zoom": [1.03, 1.08], "pan": [-8, -14], "tilt": [-8, 14], "shake": 1.6, "bob": 0.9}
    return {"base": base, "fxs": fxs, "cam": cam}


# --------------------------------------------------------------------------- #
# SCENE 2 — Nhìn quanh nhà: bàn ghế trôi, bóng đèn nhấp nháy
# --------------------------------------------------------------------------- #
def flood_look_around(**kw):
    a = Art(gradient=[(0.0, (6, 10, 14)), (0.12, (12, 18, 22)), (0.19, (30, 38, 44)),
                      (0.56, (36, 44, 45)), (0.655, (48, 56, 49)), (0.67, (40, 52, 48)),
                      (1.0, (10, 22, 26))])
    rng = np.random.default_rng(22)

    # Trần + dầm ngang
    a.poly([(0, 0), (W, 0), (W, 150), (0, 190)], fill=_rgba((6, 10, 14)))
    a.poly([(0, 188), (W, 148), (W, 172), (0, 214)], fill=_rgba((18, 24, 28)))
    # Tường bên (perspective)
    a.poly([(0, 190), (128, 255), (128, 1270), (0, 1340)], fill=_rgba((20, 28, 33)))
    a.poly([(W, 150), (W - 128, 255), (W - 128, 1270), (W, 1340)], fill=_rgba((17, 25, 30)))

    # Cửa sổ phải (vỡ) + cửa chớp gỗ trái
    _window(a, 700, 330, 1000, 742, broken=(700, 742, 150), seed=8)
    a.rect(96, 336, 372, 716, fill=_rgba((20, 26, 30)))
    for i in range(9):
        sy = 348 + i * 41
        a.rect(104, sy, 364, sy + 30, fill=_rgba((38 + (i % 2) * 5, 36, 32)))
    a.line([(96, 336), (372, 716)], (16, 22, 26, 120), width=6)

    # Đồng hồ treo tường (đứng ở 7 giờ)
    a.circle(560, 300, 62, fill=_rgba((22, 28, 32)), outline=_rgba((70, 80, 84)), width=8)
    a.line([(560, 300), (560, 344)], (190, 200, 200, 170), width=6)
    a.line([(560, 300), (524, 316)], (190, 200, 200, 170), width=6)

    # Dây điện + bóng đèn thả trần
    a.line([(560, 60), (566, 180), (556, 280), (562, 402)], _rgba((12, 16, 18)), width=7)
    a.rect(548, 396, 578, 440, fill=_rgba((38, 42, 46)))
    a.circle(563, 470, 34, fill=_rgba((255, 226, 160)))
    a.circle(563, 470, 22, fill=_rgba((255, 246, 214)))

    # Bàn gỗ trôi nghiêng (giữa trái)
    a.poly([(176, 1042), (566, 1000), (640, 1078), (238, 1132)], fill=_rgba((72, 54, 38)))
    a.poly([(238, 1132), (640, 1078), (640, 1100), (238, 1158)], fill=_rgba((44, 32, 24)))
    a.line([(236, 1130), (206, 1220)], _rgba((54, 40, 28)), width=20)
    a.line([(636, 1082), (664, 1170)], _rgba((54, 40, 28)), width=20)
    a.line([(470, 1080), (486, 1190)], _rgba((48, 36, 26)), width=18)
    # ghế nhựa đỏ trôi (phải)
    a.line([(770, 1120), (800, 1240)], _rgba((120, 58, 48)), width=14)
    a.line([(884, 1088), (900, 1206)], _rgba((120, 58, 48)), width=14)
    a.poly([(736, 1000), (900, 972), (930, 1078), (768, 1112)], fill=_rgba((136, 62, 50)))
    a.poly([(752, 872), (886, 852), (900, 980), (768, 1000)], fill=_rgba((110, 48, 40)))
    a.glow(772, 1110, 60, 26, (230, 140, 110), 0.25)

    # Thùng xốp trôi
    a.rrect(376, 1330, 520, 1392, 14, fill=_rgba((150, 152, 144)), outline=_rgba((200, 204, 192), 150), width=5)
    a.line([(396, 1360), (500, 1360)], (70, 74, 72, 150), width=5)

    # Phản chiếu bóng đèn + cửa sổ trên nước
    a.glow(563, 1380, 120, 220, (255, 198, 120), 0.30, power=1.7)
    a.glow(850, 1370, 110, 200, (84, 130, 160), 0.30, power=1.7)

    lx, ly = A.draw_hand_flashlight(a)
    base = a.finalize(vignette=0.55)

    fxs = _rain_fx(seed=31, density=0.45, speed=2200, alpha=0.30, drift=-70)
    fxs.append({"name": "bulb", "layer": radial_layer(563, 468, 430, 430, (255, 186, 100), 0.55, power=2.2),
                "alpha": 1.0, "motion": None, "mod": ("flicker", 2.3, 0.42)})
    fxs.append({"name": "bulb_cone", "layer": cone_layer(563, 500, 560, 1300, 46, 360, (255, 190, 110), 0.30, power=1.2),
                "alpha": 1.0, "motion": None, "mod": ("flicker", 2.3, 0.40)})
    fxs.append({"name": "win_col", "layer": radial_layer(850, 1380, 120, 230, (84, 134, 166), 0.28, power=1.8),
                "alpha": 1.0, "motion": None, "mod": ("steady",)})
    fxs.append({"name": "shimmer", "layer": shimmer_layer(seed=5, y1=1280, y2=1840, color=(130, 170, 180), peak=0.5, n=50),
                "alpha": 1.0, "motion": (14.0, 38.0), "mod": ("steady",)})
    fxs.append({"name": "beam", "layer": cone_layer(lx, ly, 420, 1060, 26, 210, (255, 208, 130), 0.42, power=1.4),
                "alpha": 1.0, "motion": None, "mod": ("pulse", 0.3, 0.8, 1.0)})
    cam = {"zoom": [1.02, 1.06], "pan": [42, -36], "tilt": [0, 4], "shake": 1.8, "bob": 1.2}
    return {"base": base, "fxs": fxs, "cam": cam}


# --------------------------------------------------------------------------- #
# SCENE 3 — Nhìn ra cửa: loa phát thanh ngoài ngõ, nước cuồn cuộn
# --------------------------------------------------------------------------- #
def flood_door_alley(**kw):
    a = Art(gradient=[(0.0, (20, 32, 44)), (0.29, (44, 64, 80)), (0.43, (58, 82, 96)),
                      (0.455, (44, 66, 76)), (0.6, (30, 54, 62)), (1.0, (10, 26, 34))])
    rng = np.random.default_rng(33)

    # Mây mưa
    for (cx, cy, rx, ry, col, al) in [(240, 210, 380, 150, (16, 26, 36), 150), (780, 150, 430, 160, (14, 22, 32), 160),
                                      (560, 380, 520, 130, (26, 40, 52), 140), (160, 560, 360, 100, (40, 60, 74), 120)]:
        a.ellipse(cx - rx, cy - ry, cx + rx, cy + ry, fill=_rgba(col, al))

    # Nhà xa + cây cối
    a.poly([(0, 760), (0, 610), (190, 560), (330, 640), (470, 600), (470, 800), (0, 820)], fill=_rgba((14, 24, 30)))
    a.poly([(700, 800), (700, 660), (860, 600), (1080, 690), (1080, 820)], fill=_rgba((13, 22, 28)))
    # cây chuối bên phải
    for ang in (-70, -40, -15, 12):
        r = math.radians(ang)
        a.poly([(930, 700), (930 + 200 * math.cos(r), 700 + 200 * math.sin(r)),
                (930 + 190 * math.cos(r + 0.08), 700 + 190 * math.sin(r + 0.08) + 44)], fill=_rgba((10, 20, 22)))
    # đường dây điện
    a.line([(0, 250), (300, 330), (600, 350), (770, 372)], _rgba((10, 16, 20)), width=6)
    a.line([(770, 372), (W, 250)], _rgba((10, 16, 20)), width=6)

    # Cột loa phát thanh + 2 loa sừng
    pole_x = 772
    a.rect(pole_x - 24, 392, pole_x + 24, 1400, fill=_rgba((62, 76, 82)))
    a.rect(pole_x + 4, 392, pole_x + 24, 1400, fill=_rgba((40, 52, 58)))
    a.rect(pole_x - 60, 396, pole_x + 60, 420, fill=_rgba((40, 52, 58)))
    # loa 1 (quay trái)
    a.poly([(pole_x - 60, 398), (pole_x - 190, 352), (pole_x - 190, 470), (pole_x - 60, 448)], fill=_rgba((58, 72, 78)))
    a.ellipse(pole_x - 214, 350, pole_x - 166, 472, fill=_rgba((30, 42, 48)), outline=_rgba((96, 112, 118)), width=6)
    # loa 2 (quay phải, thấp hơn)
    a.rect(pole_x + 24, 520, pole_x + 110, 540, fill=_rgba((44, 56, 62)))
    a.poly([(pole_x + 100, 520), (pole_x + 200, 486), (pole_x + 200, 590), (pole_x + 100, 556)], fill=_rgba((50, 64, 70)))
    a.ellipse(pole_x + 176, 482, pole_x + 224, 594, fill=_rgba((26, 38, 44)), outline=_rgba((92, 108, 114)), width=6)

    # Mặt nước lũ cuồn cuộn (từ y≈840)
    a.rect(0, 838, W, H, fill=_rgba((38, 62, 70), 235))
    for i in range(22):
        y = 870 + i * 46
        col = (86, 116, 122, 70 if i % 3 else 100)
        x1 = rng.uniform(-100, W - 200)
        ln = rng.uniform(180, 560)
        a.line([(x1, y), (x1 + ln * 0.5, y - rng.uniform(6, 18)), (x1 + ln, y + rng.uniform(-8, 8))], col, width=rng.uniform(3, 7))
    _ripples(a, rng, 20, W - 20, 900, 1820, n=22, color=(140, 170, 170, 46))

    # Mép cửa (khung tiền cảnh)
    a.rect(0, 0, 148, H, fill=_rgba((10, 14, 16)))
    a.rect(148, 0, 176, H, fill=_rgba((26, 32, 34)))
    a.rect(W - 148, 0, W, H, fill=_rgba((10, 14, 16)))
    a.rect(W - 176, 0, W - 148, H, fill=_rgba((26, 32, 34)))
    a.rect(0, 0, W, 118, fill=_rgba((10, 14, 16)))
    a.rect(0, 118, W, 146, fill=_rgba((26, 32, 34)))
    # cánh cửa tôn gấp bên trái
    a.poly([(176, 146), (330, 230), (330, 1520), (176, 1610)], fill=_rgba((28, 36, 40)))
    for i in range(11):
        yy = 260 + i * 112
        a.line([(190, yy), (322, yy - 34)], (56, 68, 74, 150), width=7)

    # Ánh sáng cửa + bàn tay
    a.glow(pole_x - 170, 420, 180, 140, (120, 160, 170), 0.16)
    lx, ly = A.draw_hand_flashlight(a, wx=858, wy=1592)
    base = a.finalize(vignette=0.55, bottom_fade=0.12)

    fxs = _rain_fx(seed=41, density=1.25, speed=2900, alpha=0.72, angle=17, layers=2)
    fxs.append({"name": "water_flow", "layer": shimmer_layer(seed=9, y1=850, y2=1880, color=(140, 180, 185), peak=0.55, n=95,
                                                              length=(100, 420), thickness=(4, 14)),
                "alpha": 1.0, "motion": (-36.0, 120.0), "mod": ("steady",)})
    fxs.append({"name": "beam", "layer": cone_layer(lx, ly, 640, 470, 28, 210, (255, 212, 140), 0.40, power=1.3),
                "alpha": 1.0, "motion": None, "mod": ("pulse", 0.35, 0.85, 1.0)})
    fxs += _lightning_fx([2.3, 6.1], decay=7.5, alpha=0.5)
    cam = {"zoom": [1.03, 1.09], "pan": [0, 22], "tilt": [0, 6], "shake": 2.2, "bob": 1.0}
    return {"base": base, "fxs": fxs, "cam": cam}


# --------------------------------------------------------------------------- #
# SCENE 4 — Sân sau: thuyền nhỏ bị nước cuốn lệch, dây buộc vào cột
# --------------------------------------------------------------------------- #
def flood_backyard_boat(**kw):
    a = Art(gradient=[(0.0, (18, 30, 42)), (0.24, (46, 66, 80)), (0.34, (56, 78, 88)),
                      (0.365, (20, 32, 36)), (0.50, (40, 62, 66)), (0.62, (32, 54, 60)), (1.0, (10, 24, 30))])
    rng = np.random.default_rng(44)

    # Mây
    for (cx, cy, rx, ry, col, al) in [(230, 200, 420, 150, (14, 24, 34), 150), (820, 260, 420, 140, (22, 36, 48), 140),
                                      (520, 520, 560, 120, (36, 54, 66), 130)]:
        a.ellipse(cx - rx, cy - ry, cx + rx, cy + ry, fill=_rgba(col, al))

    # Đồi xa + rặng dừa
    a.poly([(0, 690), (140, 600), (360, 560), (620, 590), (880, 520), (1080, 470), (1080, 760), (0, 760)], fill=_rgba((14, 24, 30)))
    for (tx, th) in [(300, 560), (340, 600), (900, 470), (960, 520)]:
        a.line([(tx, 760), (tx + 6, th)], _rgba((10, 18, 22)), width=10)
        for ang in (-150, -120, -90, -60, -30):
            r = math.radians(ang)
            a.line([(tx + 6, th), (tx + 6 + 76 * math.cos(r), th + 46 * math.sin(r))], _rgba((10, 18, 22)), width=9)

    # Hàng rào tôn + cọc giữa sân
    for i in range(7):
        fx = 610 + i * 70
        a.rect(fx, 760, fx + 52, 880, fill=_rgba((24 + (i % 2) * 6, 38, 44)))
    a.line([(606, 760), (1080, 748)], _rgba((44, 60, 66)), width=9)

    # Mặt nước sân sau
    a.rect(0, 892, W, H, fill=_rgba((34, 56, 62), 150))
    _ripples(a, rng, 10, W - 10, 940, 1840, n=30, color=(130, 160, 158, 52), wmax=260)

    # Thuyền nhỏ (giữa phải, hạ thấp để không bị caption che)
    hull = [(498, 1197), (590, 1293), (838, 1301), (940, 1203), (902, 1171), (544, 1165)]
    a.poly(hull, fill=_rgba((64, 48, 34)))
    a.line([(544, 1165), (902, 1171)], _rgba((140, 108, 72)), width=12)
    a.line([(590, 1293), (838, 1301)], _rgba((34, 24, 16)), width=10)
    a.poly([(558, 1173), (892, 1177), (862, 1239), (606, 1235)], fill=_rgba((34, 26, 18)))
    a.line([(640, 1177), (650, 1235)], _rgba((92, 70, 46)), width=8)
    a.line([(780, 1179), (790, 1237)], _rgba((92, 70, 46)), width=8)
    # mái chèo
    a.line([(560, 1195), (400, 1299)], _rgba((120, 96, 64)), width=10)
    a.ellipse(362, 1287, 420, 1335, fill=_rgba((120, 96, 64)))
    a.glow(680, 1235, 250, 80, (255, 190, 110), 0.16)

    # Cột gỗ + dây thừng căng (tiền cảnh trái)
    a.line([(560, 1191), (462, 1296), (352, 1462), (268, 1650)], _rgba((22, 24, 22)), width=13)
    a.line([(560, 1191), (462, 1296), (352, 1462), (268, 1650)], _rgba((168, 146, 104)), width=8)
    for off in (5, 10):
        a.line([(562 + off, 1193), (464 + off, 1298), (354 + off, 1464), (270 + off, 1652)], _rgba((120, 100, 70), 170), width=2)
    a.rrect(182, 1600, 306, H + 40, 10, fill=_rgba((50, 38, 28)))
    a.rrect(196, 1600, 230, H + 40, 10, fill=_rgba((82, 64, 44)))
    for i in range(4):
        yy = 1652 + i * 34
        a.line([(176, yy), (312, yy + 16)], _rgba((170, 148, 104)), width=15)
        a.line([(176, yy + 3), (312, yy + 19)], _rgba((102, 86, 60), 170), width=4)

    lx, ly = A.draw_hand_flashlight(a)
    base = a.finalize(vignette=0.55, bottom_fade=0.1)

    fxs = _rain_fx(seed=51, density=1.05, speed=2700, alpha=0.62, angle=15, layers=2)
    fxs.append({"name": "shimmer", "layer": shimmer_layer(seed=13, y1=900, y2=1860, color=(130, 172, 176), peak=0.5, n=70),
                "alpha": 1.0, "motion": (22.0, 80.0), "mod": ("steady",)})
    fxs.append({"name": "beam", "layer": cone_layer(lx, ly, 660, 1225, 28, 200, (255, 206, 130), 0.50, power=1.3),
                "alpha": 1.0, "motion": None, "mod": ("pulse", 0.32, 0.84, 1.0)})
    fxs += _lightning_fx([3.4], decay=6.5, alpha=0.42)
    cam = {"zoom": [1.03, 1.08], "pan": [28, -18], "tilt": [8, 10], "shake": 2.0, "bob": 1.1}
    return {"base": base, "fxs": fxs, "cam": cam}


# --------------------------------------------------------------------------- #
# SCENE 5 — Nhìn lên đồi: ánh đèn pin ra hiệu, con dốc sạt lở
# --------------------------------------------------------------------------- #
def flood_hill_light(**kw):
    a = Art(gradient=[(0.0, (16, 26, 38)), (0.22, (36, 54, 70)), (0.40, (54, 76, 90)),
                      (0.56, (40, 60, 70)), (1.0, (8, 16, 20))])
    rng = np.random.default_rng(55)

    # Mây tích
    for (cx, cy, rx, ry, col, al) in [(210, 230, 430, 150, (14, 22, 32), 150), (790, 170, 440, 150, (12, 20, 30), 160),
                                      (540, 560, 620, 150, (30, 46, 58), 130), (300, 820, 480, 120, (48, 68, 80), 110),
                                      (860, 700, 420, 130, (40, 58, 72), 120)]:
        a.ellipse(cx - rx, cy - ry, cx + rx, cy + ry, fill=_rgba(col, al))

    # Sườn đồi (tối) — dốc từ trái lên phải
    hill = [(0, 1290), (240, 1140), (520, 930), (760, 720), (930, 590), (1080, 500), (1080, 1960), (0, 1960)]
    a.poly(hill, fill=_rgba((11, 21, 25)))
    # mảng cây tối + vết sạt lở
    a.poly([(430, 1080), (585, 900), (700, 800), (676, 1010), (586, 1180), (420, 1180)], fill=_rgba((76, 58, 40)))
    a.poly([(520, 1000), (610, 900), (650, 920), (560, 1100), (470, 1140)], fill=_rgba((96, 74, 50), 200))
    for i in range(7):
        a.line([(500 + i * 22, 1030 - i * 10), (470 + i * 26, 1120 - i * 6)], (48, 36, 26, 200), width=7)
    # bụi cây / tán lá trên đồi
    for (cx, cy, r) in [(300, 1160, 90), (860, 720, 80), (1010, 620, 76), (700, 830, 54), (180, 1210, 70)]:
        a.circle(cx, cy, r, fill=_rgba((8, 16, 20)))

    # Cây chuối tiền cảnh trái
    for ang, ln in [(-78, 380), (-52, 420), (-28, 400), (4, 360)]:
        r = math.radians(ang)
        bx, by = 70, 1700
        tx, ty = bx + ln * math.cos(r), by + ln * math.sin(r)
        a.line([(bx, by), (tx, ty)], _rgba((6, 12, 14)), width=46)
        a.line([(bx + 6, by - 8), (tx + 6, ty - 6)], (16, 28, 30, 170), width=8)
    # lá tiền cảnh phải
    for ang in (-120, -95, -70):
        r = math.radians(ang)
        bx, by = 1040, 1620
        a.line([(bx, by), (bx + 260 * math.cos(r), by + 260 * math.sin(r))], _rgba((6, 12, 14)), width=52)

    # Nền sáng mờ dưới chân đồi (sương)
    a.glow(520, 1180, 420, 130, (70, 100, 116), 0.30, power=1.6)

    # Bàn tay cầm đèn pin (giữa phải, chĩa lên đồi)
    lx, ly = A.draw_hand_flashlight(a, wx=872, wy=1606, angle=-128)
    # Đèn pin trên đỉnh đồi (chấm sáng)
    a.circle(902, 604, 9, fill=_rgba((235, 248, 255)))
    a.glow(902, 604, 70, 70, (190, 230, 255), 0.55)
    base = a.finalize(vignette=0.5, bottom_fade=0.15)

    fxs = _rain_fx(seed=61, density=0.85, speed=2500, alpha=0.5, angle=20, layers=1)
    fxs.append({"name": "hill_blink", "layer": radial_layer(902, 604, 260, 260, (200, 236, 255), 0.95, power=2.4),
                "alpha": 1.0, "motion": None, "mod": ("blink", 0.92, 0.42, 0.15)})
    fxs.append({"name": "hill_dot", "layer": radial_layer(902, 604, 46, 46, (235, 248, 255), 1.0, power=1.6),
                "alpha": 1.0, "motion": None, "mod": ("blink", 0.92, 0.42, 0.15)})
    fxs.append({"name": "mist", "layer": radial_layer(520, 1160, 520, 170, (80, 112, 128), 0.25, power=1.8),
                "alpha": 1.0, "motion": (12.0, -4.0), "mod": ("pulse", 0.12, 0.7, 1.0)})
    fxs.append({"name": "beam", "layer": cone_layer(lx, ly, 902, 604, 22, 90, (255, 214, 150), 0.30, power=1.5),
                "alpha": 1.0, "motion": None, "mod": ("pulse", 0.35, 0.8, 1.0)})
    fxs += _lightning_fx([1.7, 5.8], decay=7.0, alpha=0.48)
    cam = {"zoom": [1.02, 1.07], "pan": [14, 10], "tilt": [40, -30], "shake": 2.2, "bob": 1.3}
    return {"base": base, "fxs": fxs, "cam": cam}


# --------------------------------------------------------------------------- #
# SCENE 6 — Nhìn xuống điện thoại: tin nhắn từ em gái
# --------------------------------------------------------------------------- #
def flood_phone(**kw):
    a = Art(gradient=[(0.0, (10, 16, 22)), (0.45, (18, 28, 32)), (0.8, (24, 38, 40)), (1.0, (10, 22, 26))])
    rng = np.random.default_rng(66)

    # Nền nhoè: mặt nước + mảng tối
    a.glow(540, 1650, 520, 220, (50, 80, 86), 0.35, power=1.6)
    a.ellipse(-180, 760, 340, 1400, fill=(6, 10, 14, 140))
    a.ellipse(760, 100, 1300, 760, fill=(6, 10, 14, 120))
    _ripples(a, rng, 20, W - 20, 1500, 1890, n=14, color=(120, 150, 150, 38), wmax=280, width=4)

    # Điện thoại
    px1, py1, px2, py2 = 250, 545, 830, 1465
    box = (px1, py1, px2, py2)
    A.draw_hand_phone_back(a, box)

    # vỏ máy
    a.rrect(px1 - 6, py1 - 6, px2 + 6, py2 + 6, 72, fill=_rgba((10, 12, 16)), outline=_rgba((92, 102, 118)), width=6)
    a.rrect(px1 + 14, py1 + 14, px2 - 14, py2 - 14, 54, fill=_rgba((13, 24, 42)))
    # ánh sáng màn hình
    a.glow(540, 920, 330, 470, (36, 74, 128), 0.55, power=1.7)
    a.glow(540, 1300, 300, 200, (22, 52, 96), 0.5, power=1.8)
    # tai thỏ
    a.rrect(470, 572, 610, 602, 15, fill=_rgba((6, 8, 12)))

    # thanh trạng thái
    a.text(300, 640, "19:42", 28, "bold", _rgba((225, 232, 244)), anchor="lm")
    # pin + sóng + wifi
    a.rrect(704, 628, 768, 654, 6, outline=_rgba((225, 232, 244)), width=3)
    a.rect(770, 636, 776, 646, fill=_rgba((225, 232, 244)))
    a.rect(708, 632, 720, 650, fill=_rgba((255, 159, 28)))
    for i in range(4):
        a.rect(640 + i * 10, 650 - i * 5, 646 + i * 10, 652, fill=(225, 232, 244) if i < 2 else (120, 130, 146))
    a.text(790, 640, "12%", 24, "bold", _rgba((255, 159, 28)), anchor="lm")

    # đồng hồ khoá máy
    a.text(540, 730, "19:42", 112, "xbold", _rgba((240, 244, 252)))
    a.text(540, 806, "Thứ Bảy, 19 tháng 12", 27, "reg", _rgba((166, 180, 200)))

    # thẻ thông báo
    a.rrect(292, 850, 788, 1184, 34, fill=_rgba((30, 44, 68), 240), outline=_rgba((96, 118, 152), 120), width=2)
    a.circle(332, 896, 18, fill=_rgba((255, 159, 28)))
    a.text(362, 896, "TIN NHẮN  •  EM GÁI", 25, "bold", _rgba((255, 170, 60)), anchor="lm")
    a.text(748, 896, "19:41", 22, "reg", _rgba((150, 164, 186)), anchor="rm")
    a.text(540, 968, "Anh ơi, mẹ vẫn ở", 43, "bold", _rgba((244, 247, 252)))
    a.text(540, 1030, "trong nhà.", 43, "bold", _rgba((244, 247, 252)))
    _segments_text(a, 540, 1102, [("Mẹ ", (244, 247, 252)), ("không chịu đi.", (255, 212, 0))], 43, "bold")
    a.rect(330, 1146, 750, 1148, fill=(120, 140, 170, 90))

    # đèn pin + camera ở màn hình khoá
    a.circle(356, 1372, 48, fill=(46, 60, 88, 170))
    a.poly([(344, 1348), (368, 1348), (378, 1396), (334, 1396)], fill=_rgba((225, 232, 246)))
    a.circle(724, 1372, 48, fill=(46, 60, 88, 170))
    a.rrect(704, 1352, 744, 1388, 7, outline=_rgba((225, 232, 246)), width=5)
    a.circle(724, 1370, 10, outline=_rgba((225, 232, 246)), width=5)
    # home bar
    a.rrect(452, 1424, 628, 1434, 5, fill=_rgba((206, 216, 232), 170))

    # ngón cái đè lên màn hình (góc phải dưới)
    A.draw_hand_phone_thumb(a, box)

    base = a.finalize(vignette=0.5, bottom_fade=0.14)

    fxs = _rain_fx(seed=71, density=0.5, speed=2100, alpha=0.22, drift=-60)
    fxs.append({"name": "screen_glow", "layer": radial_layer(540, 980, 420, 560, (70, 110, 180), 0.20, power=2.2),
                "alpha": 1.0, "motion": None, "mod": ("pulse", 0.22, 0.80, 1.0)})
    fxs.append({"name": "bg_shimmer", "layer": shimmer_layer(seed=17, y1=1500, y2=1900, color=(110, 150, 160), peak=0.4, n=30, length=(120, 380)),
                "alpha": 1.0, "motion": (10.0, 26.0), "mod": ("steady",)})
    cam = {"zoom": [1.02, 1.05], "pan": [0, 0], "tilt": [-6, 8], "shake": 2.4, "bob": 0.6}
    return {"base": base, "fxs": fxs, "cam": cam}


# --------------------------------------------------------------------------- #
# SCENE 7 — Quay vào nhà: nước tới ngực, bóng mẹ bên đèn dầu
# --------------------------------------------------------------------------- #
def flood_kitchen_mother(**kw):
    a = Art(gradient=[(0.0, (6, 10, 14)), (0.14, (12, 18, 22)), (0.2, (22, 30, 34)),
                      (0.62, (30, 38, 38)), (0.655, (46, 54, 48)), (0.67, (36, 48, 46)), (1.0, (9, 20, 24))])
    rng = np.random.default_rng(77)

    # Tường + trần
    a.rect(0, 0, W, 150, fill=(6, 10, 14, 230))
    a.line([(0, 150), (W, 150)], (18, 26, 30, 255), width=10)
    # Cửa sổ trái (lạnh, mưa)
    _window(a, 44, 330, 250, 700, top=(56, 90, 112), bot=(22, 46, 62), fw=16, seed=12, mullion=True)
    # Khung cửa bếp giữa (tối, ấm)
    a.rect(292, 238, 818, 1460, fill=_rgba((14, 16, 16)))
    a.rect(320, 264, 790, 1460, fill=_rgba((34, 28, 22)))
    _grad_box(a, 320, 264, 790, 1260, (46, 36, 26), (24, 22, 20))
    # kệ bếp + chai lọ mờ trong bếp
    a.rect(330, 760, 780, 778, fill=_rgba((22, 18, 14)))
    for (bx, bh) in [(700, 56), (724, 40), (672, 70), (746, 50)]:
        a.rrect(bx, 760 - bh, bx + 18, 760, 5, fill=_rgba((30, 24, 18)))
    # bàn thờ nhỏ / kệ trên
    a.rect(340, 520, 470, 534, fill=_rgba((30, 22, 16)))

    # Bóng mẹ đứng ở ngưỡng bếp (bên phải đèn dầu)
    mx = 548
    # tóc búi
    a.circle(mx + 4, 512, 40, fill=_rgba((8, 10, 12)))
    a.ellipse(mx - 50, 520, mx + 50, 660, fill=_rgba((10, 12, 14)))     # đầu
    # áo bà ba: vai + thân
    a.poly([(mx - 48, 648), (mx + 40, 644), (mx + 104, 724), (mx + 112, 1262), (mx - 112, 1262),
            (mx - 96, 730)], fill=_rgba((9, 12, 14)))
    # cánh tay buông
    a.line([(mx + 86, 730), (mx + 116, 960), (mx + 104, 1140)], _rgba((8, 11, 13)), width=44)
    a.line([(mx - 88, 734), (mx - 106, 950), (mx - 92, 1120)], _rgba((8, 11, 13)), width=42)
    # viền sáng ấm hắt từ đèn dầu bên phải
    a.line([(mx + 42, 650), (mx + 105, 726), (mx + 113, 1260)], (255, 176, 96, 120), width=7)
    a.arc(mx - 50, 520, mx + 50, 660, -70, 70, fill=(255, 176, 96, 105), width=6)

    # Đèn dầu trên kệ (bên phải mẹ)
    lx0, ly0 = 668, 900
    a.rect(628, 978, 708, 1000, fill=_rgba((30, 24, 18)))
    a.rrect(654, 940, 682, 982, 8, fill=_rgba((120, 96, 60)))
    a.poly([(656, 940), (680, 940), (690, 908), (646, 908)], fill=_rgba((255, 214, 140)))
    a.ellipse(658, 880, 678, 914, fill=_rgba((255, 240, 190)))
    a.glow(lx0, 900, 330, 330, (255, 172, 84), 0.62, power=2.0)
    a.glow(540, 700, 260, 200, (255, 170, 90), 0.16, power=2.0)

    # Mặt nước (ngang ngực) phủ phần dưới từ y≈1250
    _ripples(a, rng, 0, W, 1320, 1840, n=26, color=(140, 164, 156, 46), wmax=250)
    # phản chiếu đèn dầu trên mặt nước
    a.glow(668, 1470, 100, 250, (255, 172, 84), 0.34, power=1.8)
    # phản chiếu cửa sổ
    a.glow(150, 1480, 80, 190, (70, 116, 142), 0.26, power=1.8)

    lx, ly = A.draw_hand_flashlight(a, wx=862, wy=1590)
    base = a.finalize(vignette=0.55, bottom_fade=0.1)

    fxs = _rain_fx(seed=81, density=0.4, speed=2100, alpha=0.28, drift=-60)
    fxs.append({"name": "lamp", "layer": radial_layer(668, 900, 380, 380, (255, 168, 80), 0.52, power=2.1),
                "alpha": 1.0, "motion": None, "mod": ("flicker", 3.1, 0.24)})
    fxs.append({"name": "lamp_reflect", "layer": radial_layer(668, 1480, 110, 260, (255, 168, 80), 0.30, power=1.9),
                "alpha": 1.0, "motion": (0, 16), "mod": ("flicker", 3.1, 0.22)})
    fxs.append({"name": "shimmer", "layer": shimmer_layer(seed=19, y1=1270, y2=1880, color=(140, 164, 156), peak=0.42, n=56),
                "alpha": 1.0, "motion": (10.0, 30.0), "mod": ("steady",)})
    fxs.append({"name": "beam", "layer": cone_layer(lx, ly, 560, 760, 26, 190, (255, 212, 140), 0.32, power=1.4),
                "alpha": 1.0, "motion": None, "mod": ("pulse", 0.3, 0.82, 1.0)})
    cam = {"zoom": [1.03, 1.09], "pan": [6, -6], "tilt": [-10, 6], "shake": 2.0, "bob": 1.3}
    return {"base": base, "fxs": fxs, "cam": cam}


# --------------------------------------------------------------------------- #
# SCENE 8 — Bàn tay nắm tay nắm cửa, run; freeze frame trước lựa chọn
# --------------------------------------------------------------------------- #
def flood_door_knob(**kw):
    a = Art(gradient=[(0.0, (16, 18, 20)), (0.45, (38, 32, 26)), (0.8, (30, 26, 22)), (1.0, (12, 18, 20))])
    rng = np.random.default_rng(88)

    # Cánh cửa gỗ: các tấm ván dọc
    plank_w = 216
    for i in range(6):
        x1 = i * plank_w
        rng = np.random.default_rng(880 + i)
        shade = 34 + int(rng.integers(-4, 6)) + (6 if i == 2 else 0)
        a.rect(x1, 0, x1 + plank_w, 1900, fill=_rgba((shade + 4, shade - 4, shade - 10)))
        # vân gỗ
        for _ in range(14):
            vx = x1 + rng.uniform(16, plank_w - 16)
            vy = rng.uniform(80, 1820)
            ln = rng.uniform(70, 260)
            a.line([(vx, vy), (vx + rng.uniform(-10, 10), vy + ln)], (22, 18, 14, 120), width=rng.uniform(2, 4))
        # rãnh ván
        a.rect(x1 - 3, 0, x1 + 3, 1900, fill=_rgba((14, 12, 10)))
        a.rect(x1 + 3, 0, x1 + 8, 1900, fill=(70, 60, 48, 70))
    # thanh ngang + ổ khoá (đặt trên tay nắm, trong vùng nhìn thấy phía trên choice card)
    a.rect(0, 380, W, 436, fill=_rgba((28, 24, 20)))
    a.rect(0, 380, W, 388, fill=(86, 74, 58, 110))
    a.rrect(548, 742, 622, 862, 10, fill=_rgba((34, 30, 26)))
    a.circle(585, 774, 11, fill=_rgba((10, 10, 12)))

    # Ánh sáng lạnh hắt từ khe cửa (trên trái) + sét
    a.glow(90, 220, 320, 420, (70, 104, 138), 0.35, power=1.7)
    a.line([(0, 0), (0, 1920)], (140, 170, 200, 70), width=10)

    # Nước dâng ở mép dưới
    _ripples(a, rng, 0, W, 1700, 1890, n=14, color=(130, 158, 160, 44), wmax=260)
    a.glow(540, 1870, 520, 120, (40, 62, 70), 0.35, power=1.5)

    # Tay nắm + bàn tay
    A.draw_doorknob_hand(a, kx=585, ky=1000)
    a.glow(585, 1000, 230, 230, (255, 186, 110), 0.12, power=2.0)
    base = a.finalize(vignette=0.6)

    fxs = []
    fxs.append({"name": "water", "layer": shimmer_layer(seed=23, y1=1700, y2=1910, color=(120, 150, 156), peak=0.4, n=24, length=(100, 320)),
                "alpha": 1.0, "motion": (8.0, 22.0), "mod": ("steady",)})
    fxs += _lightning_fx([0.9, 3.6, 5.9], decay=8.0, alpha=0.5)
    cam = {"zoom": [1.03, 1.08], "pan": [0, -4], "tilt": [6, -14], "shake": 3.0, "bob": 0.5}
    return {"base": base, "fxs": fxs, "cam": cam}


PAINTERS = {
    "flood_look_down": flood_look_down,
    "flood_look_around": flood_look_around,
    "flood_door_alley": flood_door_alley,
    "flood_backyard_boat": flood_backyard_boat,
    "flood_hill_light": flood_hill_light,
    "flood_phone": flood_phone,
    "flood_kitchen_mother": flood_kitchen_mother,
    "flood_door_knob": flood_door_knob,
}
