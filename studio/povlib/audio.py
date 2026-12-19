# -*- coding: utf-8 -*-
"""Voice (Piper TTS local, fallback edge-tts) + SFX tổng hợp bằng NumPy + mixer.

Tất cả miễn phí, chạy local. Không dùng nhạc/âm thanh có bản quyền.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, resample_poly, sosfilt

SR = 44100
STUDIO_ROOT = Path(__file__).resolve().parents[1]
_PIPER_CACHE: dict[str, object] = {}

CONTINUOUS_SFX = {"rain", "water", "drone", "heartbeat", "tick"}
ONE_SHOT_SFX = {"thunder", "knock", "ding", "splash", "whoosh", "bell"}


# --------------------------------------------------------------------------- #
# WAV helpers
# --------------------------------------------------------------------------- #
def wav_duration(path: str | Path) -> float:
    with wave.open(str(path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def read_wav_mono(path: str | Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        raw = wf.readframes(wf.getnframes())
    if sw == 2:
        x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sw == 1:
        x = (np.frombuffer(raw, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0
    else:
        raise ValueError(f"unsupported sample width {sw}")
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr


def write_wav_stereo(path: str | Path, data: np.ndarray, sr: int = SR) -> None:
    data = np.clip(data, -1.0, 1.0)
    pcm = (data * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


# --------------------------------------------------------------------------- #
# TTS
# --------------------------------------------------------------------------- #
def _resolve_model(model: str) -> Path:
    p = Path(model)
    return p if p.is_absolute() else (STUDIO_ROOT / p)


def synth_voice(text: str, cache_dir: str | Path, voice_cfg: dict, force: bool = False) -> tuple[Path, float]:
    """Tổng hợp 1 câu VO, cache theo hash. Trả về (wav_path, duration_giây)."""
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    engine = voice_cfg.get("engine", "piper")
    params = {k: v for k, v in voice_cfg.items() if k not in ("engine",)}
    key_src = json.dumps({"t": text, "e": engine, **params}, ensure_ascii=False, sort_keys=True)
    key = hashlib.md5(key_src.encode("utf-8")).hexdigest()[:14]
    wav_path = cache_dir / f"vo_{key}.wav"
    if wav_path.exists() and not force:
        try:
            return wav_path, wav_duration(wav_path)
        except Exception:
            pass

    if engine == "piper":
        try:
            from piper_tts import PiperVoice, SynthesisConfig
        except ImportError as e:
            raise RuntimeError(
                f"Chưa có WAV cache cho câu «{text[:40]}…» và chưa cài piper-tts. "
                "Chạy local: python studio/setup_local.py --install && python studio/render.py "
                "<episode> --no-render, rồi commit các file mới trong studio/cache/tts/ để CI dùng."
            ) from e

        model_path = _resolve_model(voice_cfg.get("model", "voices/vi_VN-vais1000-medium.onnx"))
        if not model_path.exists():
            raise FileNotFoundError(
                f"Không thấy model Piper: {model_path}. Chạy: python studio/setup_local.py"
            )
        key_m = str(model_path)
        voice = _PIPER_CACHE.get(key_m)
        if voice is None:
            voice = PiperVoice.load(key_m)
            _PIPER_CACHE[key_m] = voice
        cfg = SynthesisConfig(
            length_scale=float(voice_cfg.get("length_scale", 1.28)),
            noise_scale=float(voice_cfg.get("noise_scale", 0.5)),
            noise_w_scale=float(voice_cfg.get("noise_w_scale", 0.333)),
            sentence_silence=float(voice_cfg.get("sentence_silence", 0.22)),
            normalize_audio=True,
        )
        with wave.open(str(wav_path), "wb") as wf:
            voice.synthesize_wav(text, wf, syn_config=cfg)
    elif engine == "edge":
        # Fallback miễn phí (cần internet): edge-tts. Lưu ý ToS của Microsoft — cân nhắc trước khi dùng thương mại.
        mp3 = cache_dir / f"vo_{key}.mp3"
        voice_name = voice_cfg.get("voice", "vi-VN-NamMinhNeural")
        rate = voice_cfg.get("rate", "-8%")
        cmd = [sys.executable, "-m", "edge_tts", "--voice", voice_name, "--rate", rate, "--text", text, "--write-media", str(mp3)]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        from imageio_ffmpeg import get_ffmpeg_exe
        subprocess.run([get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(mp3), "-ar", "24000", "-ac", "1", str(wav_path)], check=True)
    else:
        raise ValueError(f"voice engine không hỗ trợ: {engine}")
    return wav_path, wav_duration(wav_path)


# --------------------------------------------------------------------------- #
# SFX generators (mono float32, peak-normalized)
# --------------------------------------------------------------------------- #
def _norm(x: np.ndarray, peak: float = 1.0) -> np.ndarray:
    m = float(np.max(np.abs(x))) if x.size else 0.0
    return (x * (peak / m)).astype(np.float32) if m > 1e-9 else x.astype(np.float32)


def _noise(n: int, rng) -> np.ndarray:
    return rng.standard_normal(n).astype(np.float32)


def _bp(x, lo, hi, order=2):
    lo = max(20.0, lo); hi = min(SR / 2 - 100, hi)
    sos = butter(order, [lo, hi], btype="bandpass", fs=SR, output="sos")
    return sosfilt(sos, x).astype(np.float32)


def _lp(x, fc, order=2):
    sos = butter(order, min(fc, SR / 2 - 100), btype="lowpass", fs=SR, output="sos")
    return sosfilt(sos, x).astype(np.float32)


def _hp(x, fc, order=2):
    sos = butter(order, max(20.0, fc), btype="highpass", fs=SR, output="sos")
    return sosfilt(sos, x).astype(np.float32)


def _env_ar(n: int, attack: float, decay: float) -> np.ndarray:
    t = np.arange(n, dtype=np.float32) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    d = np.exp(-np.maximum(t - attack, 0) / max(decay, 1e-4))
    return (a * d).astype(np.float32)


def sfx_rain(dur, seed=1):
    n = int(dur * SR); rng = np.random.default_rng(seed)
    hi = _bp(_noise(n, rng), 700, 6500, 2)
    lo = _lp(_noise(n, rng), 260, 2) * 1.6
    t = np.arange(n, dtype=np.float32) / SR
    mod = 0.86 + 0.10 * np.sin(2 * np.pi * 0.19 * t + rng.uniform(0, 6)) + 0.04 * np.sin(2 * np.pi * 0.53 * t + 1.0)
    return _norm((hi * 0.8 + lo) * mod, 0.9)


def sfx_water(dur, seed=2):
    n = int(dur * SR); rng = np.random.default_rng(seed)
    x = _bp(_noise(n, rng), 90, 520, 2)
    t = np.arange(n, dtype=np.float32) / SR
    mod = 0.7 + 0.3 * np.sin(2 * np.pi * 0.27 * t + 0.4)
    return _norm(x * mod, 0.9)


def sfx_drone(dur, root=55.0, seed=3):
    n = int(dur * SR); rng = np.random.default_rng(seed)
    t = np.arange(n, dtype=np.float32) / SR
    x = np.zeros(n, dtype=np.float32)
    for mult, amp, lfo in [(1.0, 0.55, 0.07), (1.5, 0.30, 0.11), (2.01, 0.22, 0.05), (2.62, 0.10, 0.17), (3.0, 0.08, 0.09)]:
        ph = rng.uniform(0, 6.28)
        x += amp * np.sin(2 * np.pi * root * mult * t + ph) * (0.72 + 0.28 * np.sin(2 * np.pi * lfo * t + ph))
    x += 0.45 * _lp(_noise(n, rng), 180, 2)
    return _norm(x, 0.85)


def sfx_heartbeat(dur, bpm=74.0, seed=4):
    n = int(dur * SR); rng = np.random.default_rng(seed)
    out = np.zeros(n, dtype=np.float32)
    period = 60.0 / bpm
    nbeat = int(dur / period) + 2
    for k in range(nbeat):
        for off, amp in [(0.0, 1.0), (0.23, 0.72)]:
            start = k * period + off + 0.05
            i0 = int(start * SR)
            if i0 >= n:
                continue
            ln = int(0.34 * SR)
            ln = min(ln, n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            th = (np.sin(2 * np.pi * (62 - 18 * tt) * tt) + 0.4 * np.sin(2 * np.pi * 110 * tt)) * np.exp(-tt / 0.075)
            th += 0.25 * _lp(_noise(ln, rng), 180) * np.exp(-tt / 0.03)
            out[i0:i0 + ln] += amp * th.astype(np.float32)
    return _norm(out, 0.95)


def sfx_thunder(dur=3.2, seed=5):
    n = int(dur * SR); rng = np.random.default_rng(seed)
    rumble = _lp(_noise(n, rng), 150, 2) + 0.5 * _lp(_noise(n, rng), 70, 2)
    env = _env_ar(n, 0.06, 0.95)
    t = np.arange(n, dtype=np.float32) / SR
    env *= 0.75 + 0.25 * np.sin(2 * np.pi * 1.3 * t + rng.uniform(0, 6)) ** 2
    crack = np.zeros(n, dtype=np.float32)
    m = min(n, int(0.22 * SR))
    crack[:m] = _bp(_noise(m, rng), 500, 3500, 1) * np.exp(-np.arange(m) / (0.035 * SR))
    return _norm(rumble * env * 1.0 + crack * 0.35, 0.95)


def sfx_knock(dur=1.6, times=3, gap=0.36, seed=6):
    n = int(dur * SR); rng = np.random.default_rng(seed)
    out = np.zeros(n, dtype=np.float32)
    for k in range(int(times)):
        i0 = int((0.05 + k * gap) * SR)
        ln = min(int(0.22 * SR), n - i0)
        if ln <= 0:
            break
        tt = np.arange(ln, dtype=np.float32) / SR
        th = (np.sin(2 * np.pi * 96 * tt) + 0.6 * np.sin(2 * np.pi * 168 * tt)) * np.exp(-tt / 0.045)
        th += 0.35 * _lp(_noise(ln, rng), 900) * np.exp(-tt / 0.012)
        out[i0:i0 + ln] += (0.85 + 0.1 * (k == 0)) * th.astype(np.float32)
    return _norm(out, 0.95)


def sfx_ding(dur=1.3):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    x = np.zeros(n, dtype=np.float32)
    for f, a, d in [(880, 0.6, 0.28), (1320, 0.35, 0.20), (1760, 0.22, 0.14), (2637, 0.10, 0.09)]:
        x += a * np.sin(2 * np.pi * f * t) * np.exp(-t / d)
    a = np.clip(t / 0.006, 0, 1)
    return _norm(x * a, 0.9)


def sfx_tick(dur, period=1.0, seed=7):
    n = int(dur * SR); rng = np.random.default_rng(seed)
    out = np.zeros(n, dtype=np.float32)
    k = 0
    while k * period < dur:
        i0 = int((k * period + 0.02) * SR)
        ln = min(int(0.05 * SR), n - i0)
        if ln <= 0:
            break
        tt = np.arange(ln, dtype=np.float32) / SR
        th = np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.006) + 0.5 * _hp(_noise(ln, rng), 2500) * np.exp(-tt / 0.004)
        out[i0:i0 + ln] += th.astype(np.float32)
        k += 1
    return _norm(out, 0.7)


def sfx_splash(dur=1.6, seed=8):
    n = int(dur * SR); rng = np.random.default_rng(8 + seed)
    x = _bp(_noise(n, rng), 500, 4500, 2)
    env = _env_ar(n, 0.04, 0.45)
    t = np.arange(n, dtype=np.float32) / SR
    bub = 0.55 + 0.45 * np.sin(2 * np.pi * 7.0 * t + 0.3)
    return _norm(x * env * bub, 0.9)


def sfx_whoosh(dur=0.7, seed=9):
    n = int(dur * SR); rng = np.random.default_rng(seed)
    x = _bp(_noise(n, rng), 250, 1600, 2)
    t = np.arange(n, dtype=np.float32) / dur
    env = np.sin(np.pi * np.clip(t, 0, 1)) ** 2
    return _norm(x * env, 0.9)


def make_sfx(kind: str, dur: float, **params) -> np.ndarray:
    seed = int(params.get("seed", 1))
    if kind == "rain":
        return sfx_rain(dur, seed)
    if kind == "water":
        return sfx_water(dur, seed)
    if kind == "drone":
        return sfx_drone(dur, float(params.get("root", 55.0)), seed)
    if kind == "heartbeat":
        return sfx_heartbeat(dur, float(params.get("bpm", 74.0)), seed)
    if kind == "tick":
        return sfx_tick(dur, float(params.get("period", 1.0)), seed)
    if kind == "thunder":
        return sfx_thunder(float(params.get("length", 3.2)), seed)
    if kind == "knock":
        return sfx_knock(float(params.get("length", 1.6)), int(params.get("times", 3)), float(params.get("gap", 0.36)), seed)
    if kind == "ding":
        return sfx_ding(float(params.get("length", 1.3)))
    if kind == "splash":
        return sfx_splash(float(params.get("length", 1.6)), seed)
    if kind == "whoosh":
        return sfx_whoosh(float(params.get("length", 0.7)), seed)
    raise ValueError(f"SFX không hỗ trợ: {kind}")


# --------------------------------------------------------------------------- #
# Mixer
# --------------------------------------------------------------------------- #
def _resample_to_sr(x: np.ndarray, sr_in: int) -> np.ndarray:
    if sr_in == SR:
        return x
    g = math.gcd(SR, sr_in)
    return resample_poly(x, SR // g, sr_in // g).astype(np.float32)


def _fade(x: np.ndarray, fin: float = 0.02, fout: float = 0.06) -> np.ndarray:
    n = len(x)
    a = min(int(fin * SR), n // 2)
    b = min(int(fout * SR), n // 2)
    if a > 1:
        x[:a] *= np.linspace(0, 1, a, dtype=np.float32)
    if b > 1:
        x[-b:] *= np.linspace(1, 0, b, dtype=np.float32)
    return x


def _add_at(buf: np.ndarray, x: np.ndarray, start_sec: float, gain: float) -> None:
    i0 = int(round(start_sec * SR))
    if i0 >= len(buf):
        return
    if i0 < 0:
        x = x[-i0:]
        i0 = 0
    n = min(len(x), len(buf) - i0)
    if n <= 0:
        return
    buf[i0:i0 + n, 0] += x[:n] * gain
    buf[i0:i0 + n, 1] += x[:n] * gain


def mix_audio(ep: dict, timings: list, out_wav: str | Path, total_override: float | None = None) -> Path:
    """Trộn VO + SFX + ambience thành file WAV stereo 44.1kHz."""
    total = sum(t["dur"] for t in timings) if total_override is None else total_override
    n = int((total + 0.25) * SR)
    buf = np.zeros((n, 2), dtype=np.float32)

    # VO
    vo_gain = float(ep.get("voice", {}).get("gain", 0.98))
    for st in timings:
        for (path, sr, dur, off) in st["vo"]:
            x, sr_in = read_wav_mono(path)
            x = _resample_to_sr(x, sr_in)
            x = _fade(x.copy(), 0.012, 0.03)
            _add_at(buf, x, st["start"] + off, vo_gain)

    # SFX
    sfx_seed = 100
    for st in timings:
        spec = st["spec"]
        for item in spec.get("sfx", []) or []:
            kind = item["type"]
            gain = float(item.get("gain", 0.25))
            if kind in CONTINUOUS_SFX:
                at = float(item.get("at", 0.0))
                dur = float(item.get("dur", max(0.2, st["dur"] - at)))
                x = make_sfx(kind, dur, **{k: v for k, v in item.items() if k not in ("type", "gain", "at", "dur")})
                x = _fade(x, 0.25, 0.3) if kind in ("rain", "water", "drone") else x
                _add_at(buf, x, st["start"] + at, gain)
            elif kind in ONE_SHOT_SFX:
                length = float(item.get("length", {"thunder": 3.2, "knock": 1.6, "ding": 1.3, "splash": 1.6, "whoosh": 0.7}.get(kind, 1.0)))
                x = make_sfx(kind, float(item.get("dur", length)), **{k: v for k, v in item.items() if k not in ("type", "gain", "at", "dur")})
                _add_at(buf, x, st["start"] + float(item.get("at", 0.0)), gain)
            else:
                raise ValueError(f"SFX không hỗ trợ: {kind}")
            sfx_seed += 1

    # Whoosh báo hiệu choice card
    choice = ep.get("choice")
    if choice:
        show = float(choice.get("show", 4.4))
        _add_at(buf, make_sfx("whoosh", 0.8), total - show, 0.5)

    # Master: chống clip mềm + chuẩn hoá
    peak = float(np.max(np.abs(buf)))
    if peak > 0.95:
        buf *= 0.95 / peak
    out_wav = Path(out_wav)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    write_wav_stereo(out_wav, buf)
    return out_wav
