# -*- coding: utf-8 -*-
"""Primitives vẽ nền 2.5D + tạo layer FX (additive) ở độ phân giải output 1080x1920.

- `Art`: canvas vẽ tĩnh (supersample x oversize) với toạ độ khung 1080x1920.
- Các hàm `*_layer`: trả về ảnh RGB uint8 (H, W, 3) dùng làm layer cộng sáng (additive).
- Các hàm `draw_*_hand`: bàn tay POV (stylized) vẽ trực tiếp lên `Art`.
"""
from __future__ import annotations

import math

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FRAME_SCALE = 1.18  # độ phân giải ảnh nền so với khung thiết kế (nét hơn 1080p)
MARGIN = 150        # lề overscan mỗi phía (px thiết kế) để camera pan/zoom/shake không lộ mép
SS = 2              # supersample chống răng cưa

FONT_DIR = __import__("pathlib").Path(__file__).resolve().parent.parent / "fonts"
_FONTS = {"bold": "BeVietnamPro-Bold.ttf", "xbold": "BeVietnamPro-ExtraBold.ttf", "reg": "BeVietnamPro-Regular.ttf"}


def _rgba(c, a=255):
    return tuple(c) + (a,) if len(c) == 3 else tuple(c)


# --------------------------------------------------------------------------- #
# Gradients
# --------------------------------------------------------------------------- #
def vertical_gradient(w: int, h: int, stops) -> np.ndarray:
    """stops: [(pos 0..1, (r,g,b)), ...] → uint8 RGB (h, w, 3)."""
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)
    pos = np.array([s[0] for s in stops], dtype=np.float32)
    out = np.empty((h, 3), dtype=np.float32)
    for c in range(3):
        vals = np.array([s[1][c] for s in stops], dtype=np.float32)
        out[:, c] = np.interp(ys, pos, vals)
    out = np.clip(out + 0.5, 0, 255).astype(np.uint8)
    return np.repeat(out[:, None, :], w, axis=1)


# --------------------------------------------------------------------------- #
# Art canvas
# --------------------------------------------------------------------------- #
class Art:
    def __init__(self, gradient=None, bg=(10, 14, 18), ss: int = SS):
        self.ss = ss
        self.k = ss
        self.cw, self.ch = W * ss, H * ss
        if gradient:
            arr = vertical_gradient(self.cw, self.ch, gradient)
            self.img = Image.fromarray(arr, "RGB").convert("RGBA")
        else:
            self.img = Image.new("RGBA", (self.cw, self.ch), _rgba(bg))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    # --- coordinate helpers ------------------------------------------------
    def _p(self, x, y):
        return (x * self.k, y * self.k)

    def _pts(self, pts):
        return [(x * self.k, y * self.k) for x, y in pts]

    # --- primitives -------------------------------------------------------
    def rect(self, x1, y1, x2, y2, fill=None, outline=None, width=1):
        self.d.rectangle([x1 * self.k, y1 * self.k, x2 * self.k, y2 * self.k],
                         fill=fill, outline=outline, width=max(1, int(round(width * self.k))))

    def rrect(self, x1, y1, x2, y2, radius, fill=None, outline=None, width=1):
        self.d.rounded_rectangle([x1 * self.k, y1 * self.k, x2 * self.k, y2 * self.k],
                                 radius=radius * self.k, fill=fill, outline=outline,
                                 width=max(1, int(round(width * self.k))))

    def ellipse(self, x1, y1, x2, y2, fill=None, outline=None, width=1):
        self.d.ellipse([x1 * self.k, y1 * self.k, x2 * self.k, y2 * self.k],
                       fill=fill, outline=outline, width=max(1, int(round(width * self.k))))

    def circle(self, cx, cy, r, fill=None, outline=None, width=1):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, fill=fill, outline=outline, width=width)

    def poly(self, pts, fill=None, outline=None, width=1):
        self.d.polygon(self._pts(pts), fill=fill)
        if outline:
            self.line(list(pts) + [pts[0]], outline, width)

    def line(self, pts, fill, width=1, joint="curve"):
        self.d.line(self._pts(pts), fill=fill, width=max(1, int(round(width * self.k))), joint=joint)

    def arc(self, x1, y1, x2, y2, start, end, fill, width=1):
        self.d.arc([x1 * self.k, y1 * self.k, x2 * self.k, y2 * self.k], start, end,
                   fill=fill, width=max(1, int(round(width * self.k))))

    def pie(self, x1, y1, x2, y2, start, end, fill):
        self.d.pieslice([x1 * self.k, y1 * self.k, x2 * self.k, y2 * self.k], start, end, fill=fill)

    def text(self, x, y, s, size, weight="bold", fill=(255, 255, 255, 255), anchor="mm",
             stroke=0, stroke_fill=(0, 0, 0, 255), max_width=None):
        fs = int(size * self.k)
        f = ImageFont.truetype(str(FONT_DIR / _FONTS[weight]), fs)
        if max_width:
            while fs > 12 and self.d.textlength(s, font=f) > max_width * self.k:
                fs -= 2
                f = ImageFont.truetype(str(FONT_DIR / _FONTS[weight]), fs)
        self.d.text(self._p(x, y), s, font=f, fill=fill, anchor=anchor,
                    stroke_width=int(stroke * self.k), stroke_fill=stroke_fill)

    def glow(self, cx, cy, rx, ry, color, alpha, power=2.0):
        """Vầng sáng mềm (alpha) vẽ chìm vào nền."""
        x0, y0 = cx - rx, cy - ry
        pw, ph = max(2, round(2 * rx * self.k)), max(2, round(2 * ry * self.k))
        yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
        u = (xx / (pw - 1) - 0.5) * 2.0
        v = (yy / (ph - 1) - 0.5) * 2.0
        d = np.sqrt(u * u + v * v)
        a = np.clip(1.0 - d, 0.0, 1.0) ** power * alpha
        patch = np.zeros((ph, pw, 4), dtype=np.uint8)
        patch[..., 0], patch[..., 1], patch[..., 2] = color
        patch[..., 3] = np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)
        pim = Image.fromarray(patch, "RGBA")
        px, py = int(round(x0 * self.k)), int(round(y0 * self.k))
        # crop patch nếu vượt biên
        sx = max(0, -px)
        sy = max(0, -py)
        ex = min(pw, self.cw - px)
        ey = min(ph, self.ch - py)
        if ex > sx and ey > sy:
            pim = pim.crop((sx, sy, ex, ey))
            self.img.alpha_composite(pim, (max(0, px), max(0, py)))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def blur_rect(self, x1, y1, x2, y2, radius, alpha=90):
        """Vùng nhòe tối (giả defocus) — vẽ trực tiếp lên canvas."""
        self.d.rounded_rectangle([x1 * self.k, y1 * self.k, x2 * self.k, y2 * self.k],
                                 radius=radius * self.k, fill=(4, 6, 8, alpha))

    # --- finalize ---------------------------------------------------------
    def finalize(self, vignette=0.55, bottom_fade=0.0, top_fade=0.22) -> np.ndarray:
        """Downsample khung thiết kế → áp vignette → pad lề overscan (replicate mép tối).

        Ảnh trả về: (fh + 2m, fw + 2m, 3) RGB uint8; khung thiết kế 1080x1920 nằm giữa,
        tỉ lệ base px / design px = FRAME_SCALE.
        """
        fw, fh = round(W * FRAME_SCALE), round(H * FRAME_SCALE)
        rgb = self.img.convert("RGB").resize((fw, fh), Image.LANCZOS)
        arr = np.array(rgb).astype(np.float32)
        yy, xx = np.mgrid[0:fh, 0:fw].astype(np.float32)
        u = (xx / (fw - 1)) * 2.0 - 1.0
        v = (yy / (fh - 1)) * 2.0 - 1.0
        r = np.sqrt((u * 0.96) ** 2 + (v * 0.80) ** 2)
        vig = 1.0 - vignette * np.clip((r - 0.52) / 0.72, 0.0, 1.0) ** 1.6
        if top_fade > 0:
            vig *= 1.0 - top_fade * np.clip((-v - 0.62) / 0.38, 0.0, 1.0) ** 1.4
        if bottom_fade > 0:
            vig *= 1.0 - bottom_fade * np.clip((v - 0.52) / 0.48, 0.0, 1.0) ** 1.5
        arr *= vig[..., None]
        arr = np.clip(arr + 0.5, 0, 255).astype(np.uint8)
        m = int(round(MARGIN * FRAME_SCALE))
        return cv2.copyMakeBorder(arr, m, m, m, m, cv2.BORDER_REPLICATE)


# --------------------------------------------------------------------------- #
# Additive FX layers (output resolution W x H)
# --------------------------------------------------------------------------- #
def _to_rgb_layer(val: np.ndarray, color) -> np.ndarray:
    val = np.clip(val, 0.0, 1.0)
    out = np.empty((H, W, 3), dtype=np.uint8)
    for c in range(3):
        out[..., c] = np.clip(val * color[c] + 0.5, 0, 255).astype(np.uint8)
    return out


def radial_layer(cx, cy, rx, ry, color, peak, power=2.0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    val = np.clip(1.0 - d, 0.0, 1.0) ** power * peak
    return _to_rgb_layer(val, color)


def cone_layer(x0, y0, x1, y1, w0, w1, color, peak, power=1.5):
    """Chùm sáng hình nón từ (x0,y0) tới (x1,y1), bán kính w0→w1."""
    ax, ay = x1 - x0, y1 - y0
    L = math.hypot(ax, ay) + 1e-6
    ux, uy = ax / L, ay / L
    px, py = -uy, ux
    pad = max(w0, w1) + 4
    bx1, bx2 = int(max(0, min(x0, x1) - pad)), int(min(W, max(x0, x1) + pad))
    by1, by2 = int(max(0, min(y0, y1) - pad)), int(min(H, max(y0, y1) + pad))
    out = np.zeros((H, W, 3), dtype=np.uint8)
    if bx2 <= bx1 or by2 <= by1:
        return out
    yy, xx = np.mgrid[by1:by2, bx1:bx2].astype(np.float32)
    dx, dy = xx - x0, yy - y0
    along = dx * ux + dy * uy
    lat = dx * px + dy * py
    u = along / L
    w = w0 + (w1 - w0) * np.clip(u, 0.0, 1.0)
    val = np.where((u >= 0) & (u <= 1.15), np.clip(1.0 - (lat / np.maximum(w, 1.0)) ** 2, 0.0, 1.0) ** power, 0.0)
    val *= np.clip(1.0 - u, 0.0, 1.0) ** power * peak
    val += np.where(u > 1.0, 0.0, 0.0)
    val = np.clip(val, 0.0, 1.0)
    tmp = np.empty((by2 - by1, bx2 - bx1, 3), dtype=np.uint8)
    for c in range(3):
        tmp[..., c] = np.clip(val * color[c] + 0.5, 0, 255).astype(np.uint8)
    out[by1:by2, bx1:bx2] = tmp
    return out


def rain_layer(seed=1, density=1.0, angle_deg=14.0, length=(38, 120), width=(1.0, 2.6),
               color=(170, 200, 225), peak=0.55, blur=0.6):
    rng = np.random.default_rng(seed)
    n = int(170 * density)
    mask = np.zeros((H, W), dtype=np.float32)
    ang = math.radians(angle_deg)
    dxn, dyn = math.sin(ang), math.cos(ang)
    for _ in range(n):
        x = rng.uniform(-60, W + 60)
        y = rng.uniform(-120, H + 120)
        ln = rng.uniform(*length)
        w = rng.uniform(*width)
        a = rng.uniform(0.25, 1.0)
        x2, y2 = x + dxn * ln, y + dyn * ln
        cv2.line(mask, (int(x), int(y)), (int(x2), int(y2)), float(a), thickness=max(1, int(round(w))), lineType=cv2.LINE_AA)
    if blur > 0:
        mask = cv2.GaussianBlur(mask, (0, 0), blur)
    return _to_rgb_layer(mask * peak, color)


def shimmer_layer(seed=7, y1=700, y2=1900, color=(120, 160, 170), peak=0.5, n=70,
                  length=(60, 320), thickness=(3, 12)):
    """Vệt sáng ngang lấp lánh trên mặt nước (dùng kèm motion translate)."""
    rng = np.random.default_rng(seed)
    mask = np.zeros((H, W), dtype=np.float32)
    for _ in range(n):
        cy = rng.uniform(y1, y2)
        cx = rng.uniform(0, W)
        ln = rng.uniform(*length)
        th = rng.uniform(*thickness)
        # vệt sáng càng xuống gần càng to
        depth = (cy - y1) / max(1.0, (y2 - y1))
        ln *= 0.6 + 0.8 * depth
        th *= 0.6 + 0.9 * depth
        a = rng.uniform(0.15, 0.65)
        x1, x2 = int(cx - ln / 2), int(cx + ln / 2)
        yy1, yy2 = int(cy - th / 2), int(cy + th / 2)
        mask[max(0, yy1):min(H, yy2), max(0, x1):min(W, x2)] += a
    mask = cv2.GaussianBlur(mask, (0, 0), 7)
    return _to_rgb_layer(np.clip(mask, 0, 1) * peak, color)


def blob_layer(cx, cy, rx, ry, color, peak, power=2.0):
    return radial_layer(cx, cy, rx, ry, color, peak, power)


# --------------------------------------------------------------------------- #
# Stylized POV hands
# --------------------------------------------------------------------------- #
def _pt(x, y, flip):
    return (W - x, y) if flip else (x, y)


def _stroke(a: Art, p1, p2, color, width):
    """Đoạn thẳng có bo tròn 2 đầu (giả nét cọ / ngón tay)."""
    a.line([p1, p2], color, width=width)
    r = width / 2.0
    a.circle(p1[0], p1[1], r, fill=color)
    a.circle(p2[0], p2[1], r, fill=color)


def draw_forearm_sleeve(a: Art, wrist, elbow, w_wrist, w_elbow,
                        sleeve=(36, 40, 48), sleeve_hi=(58, 64, 74), cuff=(48, 53, 62), flip=False):
    """Ống tay áo hoodie từ elbow (dưới khung) tới wrist. flip = lật trái/phải."""
    wx, wy = _pt(*wrist, flip)
    ex, ey = _pt(*elbow, flip)
    ax, ay = wx - ex, wy - ey
    L = math.hypot(ax, ay) + 1e-6
    ux, uy = ax / L, ay / L
    px, py = -uy, ux
    c1 = (ex + px * w_elbow / 2, ey + py * w_elbow / 2)
    c2 = (ex - px * w_elbow / 2, ey - py * w_elbow / 2)
    c3 = (wx - px * w_wrist / 2, wy - py * w_wrist / 2)
    c4 = (wx + px * w_wrist / 2, wy + py * w_wrist / 2)
    a.poly([c1, c2, c3, c4], fill=_rgba(sleeve))
    # nếp gấp / highlight dọc tay áo
    hx, hy = (ex + wx) / 2 - px * w_wrist * 0.22, (ey + wy) / 2 - py * w_wrist * 0.22
    a.line([(ex - px * w_elbow * 0.22, ey - py * w_elbow * 0.22), (hx, hy), (wx - px * w_wrist * 0.24, wy - py * w_wrist * 0.24)],
           _rgba(sleeve_hi, 150), width=w_wrist * 0.16)
    # cuff (bản viền cổ tay)
    cw = w_wrist / 2 + 10
    k1 = (wx + px * cw, wy + py * cw)
    k2 = (wx - px * cw, wy - py * cw)
    k3 = (wx - px * cw * 1.03 + ux * 46, wy - py * cw * 1.03 + uy * 46)
    k4 = (wx + px * cw * 1.03 + ux * 46, wy + py * cw * 1.03 + uy * 46)
    a.poly([k2, k1, k4, k3], fill=_rgba(cuff))
    for f in (-0.55, -0.1, 0.35, 0.7):
        a.line([(wx + px * cw * f, wy + py * cw * f), (wx + px * cw * f + ux * 44, wy + py * cw * f + uy * 44)],
               _rgba((22, 25, 30), 170), width=3)


def draw_hand_flashlight(a: Art, wx=845, wy=1575, flip=False, skin=(171, 126, 102),
                         sleeve=(36, 40, 48), lens_glow=True, angle=-152.0, scale=1.0):
    """Bàn tay cầm đèn pin POV, ống tay áo hoodie từ góc dưới. Trả về toạ độ lens (x,y)."""
    elbow = (1110, 1915)
    draw_forearm_sleeve(a, (wx, wy), elbow, 196 * scale, 290 * scale, sleeve=sleeve, flip=flip)

    hx, hy = _pt(wx - 22 * scale, wy - 30 * scale, flip)
    # mu bàn tay + cổ tay
    a.ellipse(hx - 74 * scale, hy - 78 * scale, hx + 70 * scale, hy + 70 * scale, fill=_rgba(skin))
    a.ellipse(hx + 6 * scale, hy - 70 * scale, hx + 104 * scale, hy + 26 * scale, fill=_rgba(tuple(max(0, c - 28) for c in skin)))

    # trục đèn pin
    ang = math.radians(angle)
    dx, dy = math.cos(ang), math.sin(ang)
    if flip:
        dx = -dx
    px, py = -dy, dx
    def P(s, t):
        return (hx + dx * s + px * t, hy + dy * s + py * t)

    # thân đèn
    a.line([P(-70 * scale, 0), P(190 * scale, 0)], _rgba((26, 29, 34)), width=42 * scale)
    a.line([P(150 * scale, 0), P(205 * scale, 0)], _rgba((52, 56, 64)), width=58 * scale)
    a.line([P(200 * scale, 0), P(214 * scale, 0)], _rgba((88, 92, 102)), width=66 * scale)
    lx, ly = P(220 * scale, 0)
    a.circle(lx, ly, 26 * scale, fill=_rgba((255, 226, 160)))

    # ngón tay quấn quanh thân đèn (nét bo tròn)
    for i, s in enumerate([-18, 14, 46, 78]):
        s *= scale
        f1 = P(s, -46 * scale)
        f2 = P(s + 12 * scale, 46 * scale)
        col = skin if i % 2 == 0 else tuple(max(0, c - 14) for c in skin)
        _stroke(a, f1, f2, _rgba(col), 31 * scale)
        a.line([P(s - 6 * scale, -30 * scale), P(s + 2 * scale, 26 * scale)], (232, 190, 164, 55), width=6 * scale)
    # ngón cái đè lên trên
    thumb_col = _rgba(tuple(min(255, c + 8) for c in skin))
    t1, t2, t3 = P(-34 * scale, 60 * scale), P(40 * scale, -10 * scale), P(96 * scale, -14 * scale)
    _stroke(a, t1, t2, thumb_col, 35 * scale)
    _stroke(a, t2, t3, thumb_col, 35 * scale)

    if lens_glow:
        a.glow(lx, ly, 120 * scale, 120 * scale, (255, 214, 150), 0.55, power=2.2)
    return lx, ly


def draw_hand_phone_back(a: Art, phone_box, skin=(171, 126, 102), sleeve=(36, 40, 48)):
    """Phần bàn tay phía sau điện thoại (vẽ TRƯỚC khi vẽ điện thoại): ngón trái + lòng bàn tay + cổ tay."""
    x1, y1, x2, y2 = phone_box
    # lòng bàn tay + ống tay áo phía dưới
    a.ellipse(x2 - 170, y2 - 140, x2 + 150, y2 + 190, fill=_rgba(skin))
    a.poly([(x2 - 120, y2 + 60), (x2 + 170, y2 + 10), (x2 + 230, 1980), (x2 - 60, 1980)], fill=_rgba(sleeve))
    # ngón tay trái ôm mép trái
    for i in range(4):
        cy = y1 + 210 + i * 150
        a.line([(x1 - 50, cy + 30), (x1 + 26, cy)], _rgba(tuple(max(0, c - 12) for c in skin)), width=64)
        a.ellipse(x1 - 24, cy - 4, x1 + 30, cy + 40, fill=_rgba((196, 152, 128), 90))


def draw_hand_phone_thumb(a: Art, phone_box, skin=(171, 126, 102)):
    """Ngón cái bên phải (vẽ SAU khi vẽ điện thoại, đè lên màn hình)."""
    x1, y1, x2, y2 = phone_box
    tx, ty = x2 - 88, y2 - 250
    a.line([(x2 + 70, y2 + 110), (tx + 52, ty + 190), (tx, ty)], _rgba(skin), width=88)
    a.line([(tx + 40, ty + 150), (tx + 2, ty + 14)], _rgba(tuple(min(255, c + 20) for c in skin)), width=20)
    # móng tay
    a.ellipse(tx - 26, ty - 26, tx + 26, ty + 30, fill=_rgba((208, 168, 148), 180))


def draw_doorknob_hand(a: Art, kx=585, ky=1000, flip=False, skin=(171, 126, 102), sleeve=(36, 40, 48)):
    """Bàn tay nắm tay nắm cửa (scene cuối)."""
    wx, wy = _pt(kx + 185, ky + 195, flip)
    elbow = (1120, 1990) if not flip else _pt(1120, 1990, True)
    draw_forearm_sleeve(a, (wx, wy), elbow, 205, 300, sleeve=sleeve, flip=flip)
    # mu bàn tay
    a.ellipse(wx - 150, wy - 150, wx + 80, wy + 80, fill=_rgba(skin))
    # tay nắm kim loại
    a.circle(kx, ky, 104, fill=_rgba((58, 48, 38)))
    a.circle(kx, ky, 104, outline=_rgba((150, 118, 74), 200), width=10)
    a.circle(kx - 26, ky - 30, 46, fill=_rgba((120, 96, 64), 170))
    a.circle(kx, ky, 30, fill=_rgba((34, 30, 26)))
    # 4 ngón tay phủ lên tay nắm (nét bo tròn + highlight khớp)
    for i in range(4):
        ang = math.radians(-58 + i * 27)
        fx, fy = kx + math.cos(ang) * 96, ky + math.sin(ang) * 96
        col = tuple(max(0, c - 8 * (i % 2)) for c in skin)
        p_start, p_end = (fx + 46, fy + 26), (fx - 44, fy - 18)
        _stroke(a, p_start, p_end, _rgba(col), 50)
        a.line([(fx + 24, fy + 10), (fx - 26, fy - 22)], (232, 190, 164, 58), width=7)
    # ngón cái
    _stroke(a, (kx + 172, ky - 64), (kx + 62, ky - 104), _rgba(tuple(min(255, c + 8) for c in skin)), 56)
    a.line([(kx + 150, ky - 74), (kx + 78, ky - 100)], (236, 198, 174, 70), width=8)
