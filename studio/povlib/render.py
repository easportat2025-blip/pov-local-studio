# -*- coding: utf-8 -*-
"""Engine render 2.5D POV Story local: timeline → camera → FX → overlay → FFmpeg.

Đầu vào: file JSON tập truyện (xem studio/episodes/pod1_tap1.json).
Đầu ra: MP4 1080x1920 @ 30fps (hoặc preview 540x960), audio AAC stereo 44.1kHz.

Triết lý tối ưu cho máy yếu (i3 / 4GB RAM / không GPU):
- Nền oversize vẽ 1 lần/scene (Pillow), mỗi frame chỉ warp affine (OpenCV) + cộng layer FX.
- Overlay UI gom thành 1 composite duy nhất cho mỗi trạng thái (caption + HUD + rule/choice),
  blend bằng số nguyên uint16 trên đúng vùng bbox.
- Preview scale 0.5 giảm ~4x khối lượng pixel.
"""
from __future__ import annotations

import argparse
import gc
import json
import math
import subprocess
import sys
import time
import wave
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

STUDIO_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = STUDIO_ROOT.parent
if str(STUDIO_ROOT) not in sys.path:
    sys.path.insert(0, str(STUDIO_ROOT))

from povlib import audio as A  # noqa: E402
from povlib import ui as U  # noqa: E402
from povlib.art import MARGIN as ART_MARGIN  # noqa: E402
from povlib.scenes import PAINTERS  # noqa: E402

DESIGN_W, DESIGN_H = 1080, 1920

# Console Windows mặc định cp1252 → ép UTF-8 để in tiếng Việt không lỗi
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


# --------------------------------------------------------------------------- #
# Parsing helpers
# --------------------------------------------------------------------------- #
def parse_caption(text: str) -> list[list[tuple[str, bool]]]:
    """'NƯỚC DÂNG *1 MÉT*\\nMỖI *10 PHÚT*' → [[('NƯỚC DÂNG ', False), ('1 MÉT', True)], ...]."""
    lines = []
    for raw_line in text.split("\n"):
        segs: list[tuple[str, bool]] = []
        for i, part in enumerate(raw_line.split("*")):
            if part:
                segs.append((part, i % 2 == 1))
        if segs:
            lines.append(segs)
    return lines


def fmt_time(sec: int) -> str:
    sec = max(0, int(sec))
    return f"{sec // 60}:{sec % 60:02d}"


# --------------------------------------------------------------------------- #
# Overlay pieces
# --------------------------------------------------------------------------- #
@dataclass
class Piece:
    img: Image.Image  # RGBA
    x: int
    y: int

    @property
    def w(self) -> int:
        return self.img.size[0]

    @property
    def h(self) -> int:
        return self.img.size[1]


# --------------------------------------------------------------------------- #
# FX layers
# --------------------------------------------------------------------------- #
@dataclass
class PreparedFX:
    layer: np.ndarray
    alpha: float
    motion: tuple[float, float] | None
    mod: tuple


def fx_factor(mod: tuple, t: float, idx: int) -> float:
    """Hệ số nhân cường độ cho layer FX (đã gồm alpha chưa? chưa — nhân alpha riêng)."""
    kind = mod[0]
    if kind == "steady":
        return 1.0
    if kind == "flicker":
        # mod = ("flicker", hz, depth)
        hz, depth = float(mod[1]), float(mod[2])
        w = 2 * math.pi
        s = 0.62 + 0.22 * math.sin(w * hz * t + idx) + 0.11 * math.sin(w * hz * 2.37 * t + 1.3 + idx) \
            + 0.05 * math.sin(w * hz * 0.41 * t + 0.5)
        dip = 0.5 + 0.5 * math.sin(w * hz * 1.73 * t + idx * 1.7)
        if dip > 0.80:
            s *= 1.0 - 0.55 * (dip - 0.80) / 0.20
        return max(0.0, 1.0 - depth * (1.0 - s))
    if kind == "blink":
        # mod = ("blink", hz, duty, min_k)
        hz, duty, min_k = float(mod[1]), float(mod[2]), float(mod[3])
        phase = (t * hz) % 1.0
        if phase < duty:
            on = min(1.0, phase / 0.012 + 0.15, (duty - phase) / 0.014 + 0.15)
            on = max(0.0, min(1.0, on))
        else:
            on = 0.0
        return min_k + (1.0 - min_k) * on
    if kind == "flash":
        # mod = ("flash", [times...], decay)
        times, decay = mod[1], float(mod[2])
        v = 0.0
        for tt in times:
            dt = t - float(tt)
            if dt >= 0:
                v += math.exp(-dt * decay)
                if dt < 0.30:
                    v += 0.55 * math.exp(-dt * 15.0) * (0.5 + 0.5 * math.sin(dt * 95.0 + tt))
        return min(1.35, v)
    if kind == "pulse":
        # mod = ("pulse", hz, lo, hi)
        hz, lo, hi = float(mod[1]), float(mod[2]), float(mod[3])
        s = 0.5 + 0.34 * math.sin(2 * math.pi * hz * t + idx) + 0.16 * math.sin(2 * math.pi * hz * 2.0 * t + 0.7)
        return lo + (hi - lo) * s
    return 1.0


class PreparedScene:
    """Scene đã vẽ nền + chuẩn bị FX; render từng frame theo thời gian cục bộ."""

    def __init__(self, st: dict, R: "Renderer"):
        self.st = st
        self.R = R
        spec = st["spec"]
        painter = PAINTERS[spec["painter"]]
        art = painter(**(spec.get("params") or {}))
        self.base = np.ascontiguousarray(art["base"])
        self.oh, self.ow = self.base.shape[:2]
        # base px / design px (ảnh nền gồm khung thiết kế + lề overscan 2*ART_MARGIN)
        self.kpx = self.ow / (DESIGN_W + 2.0 * ART_MARGIN)
        self.fxs: list[PreparedFX] = []
        for fx in art.get("fxs", []):
            layer = fx["layer"]
            if R.scale != 1.0:
                layer = cv2.resize(layer, (R.ow, R.oh), interpolation=cv2.INTER_AREA)
            self.fxs.append(PreparedFX(layer=np.ascontiguousarray(layer), alpha=float(fx.get("alpha", 1.0)),
                                       motion=tuple(fx["motion"]) if fx.get("motion") else None,
                                       mod=tuple(fx.get("mod") or ("steady",))))
        self.cam = {**(art.get("cam") or {}), **(spec.get("cam") or {})}
        self.freeze_at = None
        if st["is_last"] and R.choice is not None and spec.get("freeze", True):
            self.freeze_at = max(0.0, st["dur"] - R.choice_show)
        self.frozen: np.ndarray | None = None

    # --- camera ------------------------------------------------------------
    def _cam_matrix(self, t: float) -> np.ndarray:
        cam, R = self.cam, self.R
        dur = max(self.st["dur"], 1e-3)
        p = min(1.0, max(0.0, t / dur))
        if cam.get("ease", "inout") == "inout":
            e = p * p * (3.0 - 2.0 * p)
        else:
            e = p
        z0, z1 = cam.get("zoom", [1.02, 1.06])
        z = float(z0) + (float(z1) - float(z0)) * e
        pan = cam.get("pan", [0.0, 0.0])
        tilt = cam.get("tilt", [0.0, 0.0])
        px = float(pan[0]) + (float(pan[1]) - float(pan[0])) * e
        py = float(tilt[0]) + (float(tilt[1]) - float(tilt[0])) * e
        shake = float(cam.get("shake", 1.5))
        bob = float(cam.get("bob", 1.0))
        w = 2 * math.pi
        jx = shake * (1.5 * math.sin(w * 0.33 * t + 0.4) + 0.8 * math.sin(w * 0.87 * t + 1.9)
                      + 0.45 * math.sin(w * 2.30 * t + 0.7)) + bob * 1.6 * math.sin(w * 0.95 * t + 0.3)
        jy = shake * (1.1 * math.sin(w * 0.41 * t + 2.2) + 0.7 * math.sin(w * 1.07 * t + 0.5)) \
            + bob * 3.0 * math.sin(w * 1.9 * t + 0.1) + bob * 0.8 * math.sin(w * 3.8 * t + 0.9)
        roll = math.radians(0.18 * shake * (0.6 * math.sin(w * 0.27 * t + 0.8) + 0.4 * math.sin(w * 0.63 * t + 2.0)))
        s = z * self.kpx / R.scale  # source(base) px / output px
        c, sn = math.cos(roll), math.sin(roll)
        ow, oh = R.ow, R.oh
        cx = self.ow / 2.0 + px * self.kpx
        cy = self.oh / 2.0 + py * self.kpx
        tx = cx - (s * c * ow / 2.0 - s * sn * oh / 2.0) + jx * R.scale
        ty = cy - (s * sn * ow / 2.0 + s * c * oh / 2.0) + jy * R.scale
        return np.float32([[s * c, -s * sn, tx], [s * sn, s * c, ty]])

    # --- frame -------------------------------------------------------------
    def _render_raw(self, t: float) -> np.ndarray:
        R = self.R
        M = self._cam_matrix(t)
        # M là ánh xạ output → source (ma trận nghịch đảo) → cần WARP_INVERSE_MAP
        warp_flags = cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP
        frame = cv2.warpAffine(self.base, M, (R.ow, R.oh), flags=warp_flags,
                               borderMode=cv2.BORDER_REFLECT)
        for i, fx in enumerate(self.fxs):
            k = fx.alpha * fx_factor(fx.mod, t, i)
            if k <= 0.004:
                continue
            layer = fx.layer
            if fx.motion is not None:
                mx, my = fx.motion
                # motion tính theo px thiết kế → đổi sang px output; nội dung dịch +dx,+dy
                dx = (mx * t * R.scale) % R.ow
                dy = (my * t * R.scale) % R.oh
                Mt = np.float32([[1, 0, -dx], [0, 1, -dy]])
                layer = cv2.warpAffine(layer, Mt, (R.ow, R.oh), flags=warp_flags,
                                       borderMode=cv2.BORDER_WRAP)
            if k >= 0.98:
                cv2.add(frame, layer, dst=frame)
            else:
                cv2.addWeighted(frame, 1.0, layer, float(k), 0.0, dst=frame)
        return frame

    def render(self, t: float) -> np.ndarray:
        if self.freeze_at is not None and t >= self.freeze_at - 1e-9:
            if self.frozen is None:
                self.frozen = self._render_raw(self.freeze_at)
            return self.frozen.copy()
        return self._render_raw(t)


# --------------------------------------------------------------------------- #
# Renderer
# --------------------------------------------------------------------------- #
class Renderer:
    def __init__(self, ep: dict, ep_path: Path, scale: float = 1.0, *, force_tts: bool = False,
                 crf: int = 20, preset: str = "veryfast", grain: int = 7, fps: int | None = None,
                 tts_dir: Path | None = None):
        self.ep = ep
        self.ep_path = ep_path
        self.scale = float(scale)
        self.ow = int(round(DESIGN_W * self.scale / 2.0) * 2)
        self.oh = int(round(DESIGN_H * self.scale / 2.0) * 2)
        self.fps = int(fps or ep.get("fps", 30))
        self.force_tts = force_tts
        self.crf = int(crf)
        self.preset = preset
        self.grain = int(grain)
        self.build_dir = STUDIO_ROOT / "build"
        self.build_dir.mkdir(parents=True, exist_ok=True)
        self.tts_dir = tts_dir or (STUDIO_ROOT / "cache" / "tts")
        self.ep_id = ep.get("id", ep_path.stem)
        self.choice = ep.get("choice")
        self.choice_show = float(self.choice.get("show", 4.6)) if self.choice else 0.0
        self.choice_start = 0.0
        self.timings: list[dict] = []
        self.total = 0.0
        self.total_frames = 0
        self._hud_cache: dict[tuple, Piece] = {}
        self._choice_piece: Piece | None = None
        self._comp_key = None
        self._comp = None
        self.audio_wav = self.build_dir / f"{self.ep_id}_audio.wav"

    # --- timeline ----------------------------------------------------------
    def build_timeline(self) -> None:
        ep = self.ep
        voice = ep.get("voice", {}) or {}
        raw = []
        for si, spec in enumerate(ep["scenes"]):
            lead = float(spec.get("pad_lead", ep.get("pad_lead", 0.25)))
            gap = float(spec.get("vo_gap", ep.get("vo_gap", 0.32)))
            tail = float(spec.get("pad_tail", ep.get("pad_tail", 0.55)))
            t = lead
            vo_list = []
            caps = []
            for item in spec.get("vo", []) or []:
                if isinstance(item, str):
                    item = {"text": item}
                text = item["text"].strip()
                cfg = {**voice, **(item.get("voice") or {})}
                wav, dur = A.synth_voice(text, self.tts_dir, cfg, force=self.force_tts)
                with wave.open(str(wav), "rb") as wf:
                    sr = wf.getframerate()
                vo_list.append({"text": text, "wav": str(wav), "sr": sr, "dur": dur, "at": t})
                chunks = item.get("cap") or []
                if chunks:
                    weights = [max(4, len(c.replace("*", "").replace("\n", " "))) for c in chunks]
                    tot = float(sum(weights))
                    ct = t
                    for c, wgt in zip(chunks, weights):
                        cd = dur * wgt / tot
                        caps.append({"t0": ct, "t1": ct + cd, "text": c})
                        ct += cd
                t += dur + gap
            vo_end = (t - gap) if vo_list else 0.0
            min_d = float(spec.get("min_duration", 0.0))
            dur_scene = max(min_d, vo_end + tail)
            caps = caps + [dict(c) for c in (spec.get("captions") or [])]
            raw.append({"index": si, "id": spec.get("id", f"s{si + 1}"), "spec": spec,
                        "painter": spec["painter"], "dur": dur_scene, "vo": vo_list, "captions": caps})
        # Lượng tử hoá theo frame để video/audio khớp tuyệt đối
        f = 0
        for i, st in enumerate(raw):
            n = max(1, int(round(st["dur"] * self.fps)))
            st["frames"] = n
            st["start"] = f / self.fps
            st["dur"] = n / self.fps
            st["is_last"] = (i == len(raw) - 1)
            f += n
        self.total_frames = f
        self.total = f / self.fps
        self.timings = raw
        self.choice_start = self.total - self.choice_show if self.choice else self.total + 1e9

    def save_timeline(self) -> None:
        data = {
            "id": self.ep_id, "title": self.ep.get("title", ""), "fps": self.fps,
            "size": [self.ow, self.oh], "scale": self.scale,
            "total_frames": self.total_frames, "total_sec": round(self.total, 3),
            "choice_start": round(self.choice_start, 3),
            "scenes": [
                {"index": st["index"], "id": st["id"], "painter": st["painter"],
                 "start": round(st["start"], 3), "dur": round(st["dur"], 3), "frames": st["frames"],
                 "vo": [{"at": round(v["at"], 3), "dur": round(v["dur"], 3), "text": v["text"]} for v in st["vo"]],
                 "captions": [{"t0": round(c["t0"], 3), "t1": round(c["t1"], 3), "text": c["text"]}
                              for c in st["captions"]]}
                for st in self.timings
            ],
        }
        (self.build_dir / f"{self.ep_id}_timeline.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    # --- overlay pieces ----------------------------------------------------
    def _make_piece(self, layer: np.ndarray, bbox) -> Piece | None:
        x1, y1, x2, y2 = [int(v) for v in bbox]
        cx1, cy1, cx2, cy2 = max(0, x1), max(0, y1), min(DESIGN_W, x2), min(DESIGN_H, y2)
        if cx2 <= cx1 or cy2 <= cy1:
            return None
        sub = layer[cy1 - y1:cy2 - y1, cx1 - x1:cx2 - x1]
        img = Image.fromarray(np.ascontiguousarray(sub), "RGBA")
        sx, sy = self.ow / DESIGN_W, self.oh / DESIGN_H
        if self.scale != 1.0:
            img = img.resize((max(1, int(round((cx2 - cx1) * sx))), max(1, int(round((cy2 - cy1) * sy)))),
                             Image.LANCZOS)
        return Piece(img=img, x=int(round(cx1 * sx)), y=int(round(cy1 * sy)))

    def _make_widget_piece(self, layer: np.ndarray, x: float, y: float) -> Piece:
        img = Image.fromarray(np.ascontiguousarray(layer), "RGBA")
        sx, sy = self.ow / DESIGN_W, self.oh / DESIGN_H
        if self.scale != 1.0:
            img = img.resize((max(1, int(round(layer.shape[1] * sx))), max(1, int(round(layer.shape[0] * sy)))),
                             Image.LANCZOS)
        return Piece(img=img, x=int(round(x * sx)), y=int(round(y * sy)))

    def prepare_scene_overlays(self, st: dict) -> tuple[list[tuple[float, float, Piece]], list[tuple[float, float, Piece]]]:
        caps = []
        for c in st["captions"]:
            piece = self._make_piece(*U.make_caption_layer(parse_caption(c["text"])))
            if piece is not None:
                caps.append((c["t0"], c["t1"], piece))
        rules = []
        rule = st["spec"].get("rule")
        if rule:
            top_y = int(rule.get("top_y", 310))
            layer, bbox = U.make_rule_card(rule["header"], rule["lines"], top_y=top_y)
            piece = self._make_piece(layer, bbox)
            r_at = float(rule.get("at", 0.4))
            r_dur = float(rule.get("dur", max(1.0, st["dur"] - r_at - 0.2)))
            if piece is not None:
                rules.append((r_at, r_at + r_dur, piece))
        return caps, rules

    def prepare_global_overlays(self) -> None:
        if self.choice:
            a = self.choice["a"]
            b = self.choice["b"]
            layer, bbox = U.make_choice_card(self.choice.get("question", "BẠN CHỌN A HAY B?"),
                                             (a[0], a[1]), (b[0], b[1]))
            self._choice_piece = self._make_piece(layer, bbox)

    def _hud_piece(self, timer_text: str) -> Piece | None:
        hud = self.ep.get("hud")
        if not hud:
            return None
        label = hud.get("label", "CÒN LẠI")
        battery_pct = float(hud.get("battery", 12))
        battery_text = hud.get("battery_text") or f"PIN {int(round(battery_pct))}%"
        key = (label, timer_text, battery_text, battery_pct)
        piece = self._hud_cache.get(key)
        if piece is None:
            layer = U.make_hud_layer(label, timer_text, battery_text, battery_pct)
            piece = self._make_widget_piece(layer, float(hud.get("x", 56)), float(hud.get("y", 300)))
            self._hud_cache[key] = piece
        return piece

    # --- composite blend ---------------------------------------------------
    def _build_comp(self, pieces: list[Piece]):
        ow, oh = self.ow, self.oh
        x1 = max(0, min(p.x for p in pieces))
        y1 = max(0, min(p.y for p in pieces))
        x2 = min(ow, max(p.x + p.w for p in pieces))
        y2 = min(oh, max(p.y + p.h for p in pieces))
        if x2 <= x1 or y2 <= y1:
            return None
        canvas = Image.new("RGBA", (x2 - x1, y2 - y1), (0, 0, 0, 0))
        for p in pieces:
            sx = max(0, x1 - p.x)
            sy = max(0, y1 - p.y)
            dx = max(0, p.x - x1)
            dy = max(0, p.y - y1)
            w = min(p.w - sx, (x2 - x1) - dx)
            h = min(p.h - sy, (y2 - y1) - dy)
            if w > 0 and h > 0:
                canvas.alpha_composite(p.img, dest=(dx, dy), source=(sx, sy, sx + w, sy + h))
        arr = np.asarray(canvas)
        a = arr[..., 3:4].astype(np.uint16)
        ov_pre = arr[..., :3].astype(np.uint16) * a
        inv = 255 - a
        return (x1, y1, x2, y2, ov_pre, inv)

    def _apply_overlay(self, frame: np.ndarray, pieces: list[Piece]) -> None:
        if not pieces:
            self._comp_key = None
            self._comp = None
            return
        key = tuple(id(p) for p in pieces)
        if key != self._comp_key:
            self._comp_key = key
            self._comp = self._build_comp(pieces)
        comp = self._comp
        if comp is None:
            return
        x1, y1, x2, y2, ov_pre, inv = comp
        roi = frame[y1:y2, x1:x2]
        out = (roi.astype(np.uint16) * inv + ov_pre + 127) // 255
        roi[:] = out.astype(np.uint8)

    def state_pieces(self, st: dict, st_rt: dict, gt: float, local_t: float) -> list[Piece]:
        pieces: list[Piece] = []
        choice_active = self.choice is not None and gt >= self.choice_start - 1e-4
        rule_active = False
        for t0, t1, piece in st_rt["rules"]:
            if t0 <= local_t < t1:
                pieces.append(piece)
                rule_active = True
        if not choice_active:
            for t0, t1, piece in st_rt["caps"]:
                if t0 <= local_t < t1:
                    pieces.append(piece)
                    break
        hud = self.ep.get("hud")
        if hud and not rule_active:
            remaining = float(hud.get("timer_start", 600)) - gt
            sec = int(math.ceil(remaining - 1e-6)) if remaining > 0 else 0
            piece = self._hud_piece(fmt_time(sec))
            if piece is not None:
                pieces.append(piece)
        if choice_active and self._choice_piece is not None:
            pieces.append(self._choice_piece)
        return pieces

    # --- audio -------------------------------------------------------------
    def build_audio(self) -> Path:
        timings = []
        for st in self.timings:
            timings.append({
                "start": st["start"], "dur": st["dur"], "spec": st["spec"],
                "vo": [(v["wav"], v["sr"], v["dur"], v["at"]) for v in st["vo"]],
            })
        return A.mix_audio(self.ep, timings, self.audio_wav, total_override=self.total)

    # --- main render -------------------------------------------------------
    def render(self, out_path: Path, max_seconds: float | None = None) -> Path:
        from imageio_ffmpeg import get_ffmpeg_exe

        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        t_audio = time.time()
        wav_path = self.build_audio()
        print(f"[audio] trộn xong {wav_path.name} ({wav_path.stat().st_size / 1024:.0f} KB) "
              f"trong {time.time() - t_audio:.1f}s · tổng {self.total:.1f}s / {self.total_frames} frames")
        self.prepare_global_overlays()

        cmd = [get_ffmpeg_exe(), "-y", "-loglevel", "error",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{self.ow}x{self.oh}", "-r", str(self.fps), "-i", "-",
               "-i", str(wav_path)]
        vf = f"noise=alls={self.grain}:allf=t+u" if self.grain > 0 else "null"
        cmd += ["-vf", vf, "-c:v", "libx264", "-preset", self.preset, "-crf", str(self.crf),
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
                "-shortest", "-movflags", "+faststart"]
        if self.ep.get("title"):
            cmd += ["-metadata", f"title={self.ep['title']}"]
        cmd += [str(out_path)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None
        t0 = time.time()
        done = 0
        budget = int(max_seconds * self.fps) if max_seconds else None
        try:
            for st in self.timings:
                if budget is not None and done >= budget:
                    break
                ts = time.time()
                caps, rules = self.prepare_scene_overlays(st)
                st_rt = {"caps": caps, "rules": rules}
                scene_rt = PreparedScene(st, self)
                tp = time.time() - ts
                n = st["frames"]
                if budget is not None:
                    n = min(n, budget - done)
                for i in range(n):
                    local_t = st["start"] + i / self.fps
                    frame = scene_rt.render(i / self.fps)
                    pieces = self.state_pieces(st, st_rt, local_t, i / self.fps)
                    self._apply_overlay(frame, pieces)
                    proc.stdin.write(frame.tobytes())
                    done += 1
                el = time.time() - t0
                print(f"[scene {st['index'] + 1}/{len(self.timings)}] {st['id']} · {n} frames "
                      f"({st['dur']:.1f}s) · chuẩn bị {tp:.1f}s · tổng {done}/{self.total_frames} frames "
                      f"· {done / max(el, 1e-3):.1f} fps · còn ~{(self.total_frames - done) / max(done / max(el, 1e-3), 1e-3):.0f}s")
                del scene_rt
                gc.collect()
        finally:
            try:
                proc.stdin.close()
            except Exception:
                pass
            rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg lỗi (exit {rc})")
        size_mb = out_path.stat().st_size / (1024 * 1024)
        print(f"[done] {out_path} · {size_mb:.1f} MB · {done} frames · {time.time() - t0:.1f}s render")
        return out_path


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def resolve_episode(arg: str) -> Path:
    p = Path(arg)
    if p.exists():
        return p.resolve()
    cand = STUDIO_ROOT / arg
    if cand.exists():
        return cand.resolve()
    cand = STUDIO_ROOT / "episodes" / arg
    if cand.exists():
        return cand.resolve()
    raise FileNotFoundError(f"Không tìm thấy episode: {arg}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Render POV Story 2.5D local (miễn phí, nhẹ).")
    ap.add_argument("episode", help="File JSON tập truyện (vd episodes/pod1_tap1.json)")
    ap.add_argument("--preview", action="store_true", help="Render nháp 540x960, CRF cao (nhanh ~4x)")
    ap.add_argument("--scale", type=float, default=None, help="Tỉ lệ render (0.5 = 540x960, mặc định 1.0)")
    ap.add_argument("--out", default=None, help="Đường dẫn MP4 đầu ra")
    ap.add_argument("--crf", type=int, default=None, help="Chất lượng x264 (nhỏ = đẹp hơn, mặc định 20; preview 28)")
    ap.add_argument("--preset", default=None, help="Preset x264 (mặc định veryfast; preview ultrafast)")
    ap.add_argument("--grain", type=int, default=None, help="Cường độ film grain (mặc định 7; preview 5)")
    ap.add_argument("--fps", type=int, default=None, help="Ghi đè FPS")
    ap.add_argument("--force-tts", action="store_true", help="Bỏ qua cache TTS, tổng hợp lại giọng")
    ap.add_argument("--max-seconds", type=float, default=None, help="Chỉ render N giây đầu (debug nhanh)")
    ap.add_argument("--no-render", action="store_true", help="Chỉ tạo timeline + audio + kiểm tra, không encode video")
    args = ap.parse_args(argv)

    ep_path = resolve_episode(args.episode)
    ep = json.loads(ep_path.read_text(encoding="utf-8-sig"))
    scale = args.scale if args.scale is not None else (0.5 if args.preview else 1.0)
    crf = args.crf if args.crf is not None else (28 if args.preview else 20)
    preset = args.preset if args.preset is not None else ("ultrafast" if args.preview else "veryfast")
    grain = args.grain if args.grain is not None else (5 if args.preview else 7)

    R = Renderer(ep, ep_path, scale=scale, force_tts=args.force_tts, crf=crf, preset=preset,
                 grain=grain, fps=args.fps)
    t0 = time.time()
    R.build_timeline()
    R.save_timeline()
    print(f"[timeline] {R.ep_id}: {len(R.timings)} cảnh · {R.total:.1f}s · {R.total_frames} frames "
          f"@ {R.fps}fps · {R.ow}x{R.oh} · chuẩn bị {time.time() - t0:.1f}s")
    for st in R.timings:
        print(f"  {st['index'] + 1}. {st['id']:<18} {st['start']:6.1f}s → {st['start'] + st['dur']:6.1f}s "
              f"({st['dur']:.1f}s) · {len(st['vo'])} câu VO · {len(st['captions'])} caption")
    if args.no_render:
        R.build_audio()
        print(f"[no-render] audio: {R.audio_wav}")
        return 0

    if args.out:
        out = Path(args.out)
    elif args.preview or scale < 1.0:
        out = STUDIO_ROOT / "build" / f"{R.ep_id}_preview.mp4"
    else:
        out = REPO_ROOT / "renders" / f"{R.ep_id}.mp4"
    R.render(out, max_seconds=args.max_seconds)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
