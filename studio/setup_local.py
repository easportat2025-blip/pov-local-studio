#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cài & kiểm tra môi trường local cho POV Local Studio (ngân sách 0đ).

Chạy từ thư mục gốc repo:
    python studio/setup_local.py              # kiểm tra thư viện + tải voice Piper nếu thiếu + chạy thử --no-render
    python studio/setup_local.py --install    # cài thư viện còn thiếu bằng pip trước
    python studio/setup_local.py --no-verify  # bỏ bước chạy thử timeline/audio

Script chỉ dùng thư viện chuẩn của Python (chạy được trước khi cài gì).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

STUDIO = Path(__file__).resolve().parent
REPO = STUDIO.parent

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# (module import, tên gói pip, bắt buộc?)
DEPS = [
    ("PIL", "pillow", True),
    ("numpy", "numpy", True),
    ("scipy", "scipy", True),
    ("cv2", "opencv-python-headless", True),
    ("imageio_ffmpeg", "imageio-ffmpeg", True),
    ("piper_tts", "piper-tts", False),
]

# Voice Piper vi_VN-vais1000-medium (CC-BY 4.0 — xem studio/voices/MODEL_CARD.txt)
HF_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/vi/vi_VN/vais1000/medium/"
VOICE_FILES = [
    ("vi_VN-vais1000-medium.onnx", "vi_VN-vais1000-medium.onnx", 63_221_984),
    ("vi_VN-vais1000-medium.onnx.json", "vi_VN-vais1000-medium.onnx.json", 6_197),
    ("MODEL_CARD.txt", "MODEL_CARD", 538),
]

FONTS = ["BeVietnamPro-Bold.ttf", "BeVietnamPro-Regular.ttf", "BeVietnamPro-ExtraBold.ttf"]


def has_module(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:
        return False


def step_check_python() -> None:
    v = sys.version_info
    print(f"[python] {sys.version.split()[0]} ({sys.executable})")
    if v < (3, 10):
        print("[LỖI] Cần Python 3.10 trở lên (khuyến nghị 3.12).")
        raise SystemExit(1)


def step_deps(install: bool) -> bool:
    """Trả về True nếu đủ thư viện bắt buộc."""
    missing_core = [pkg for mod, pkg, req in DEPS if req and not has_module(mod)]
    missing_opt = [pkg for mod, pkg, req in DEPS if not req and not has_module(mod)]
    if missing_core and install:
        print(f"[pip] thiếu {', '.join(missing_core)} → cài bằng studio/requirements.txt ...")
        rc = subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(STUDIO / "requirements.txt")]).returncode
        if rc != 0:
            print("[LỖI] pip install thất bại. Thử: python -m pip install --upgrade pip rồi chạy lại.")
            return False
        missing_core = [pkg for mod, pkg, req in DEPS if req and not has_module(mod)]
        missing_opt = [pkg for mod, pkg, req in DEPS if not req and not has_module(mod)]
    if missing_core:
        print(f"[LỖI] Thiếu thư viện bắt buộc: {', '.join(missing_core)}")
        print("      Chạy: python -m pip install -r studio/requirements.txt")
        print("      (hoặc: python studio/setup_local.py --install)")
    else:
        print("[deps] đủ thư viện bắt buộc: pillow, numpy, scipy, opencv, imageio-ffmpeg")
    if missing_opt:
        print("[deps] thiếu piper-tts (tuỳ chọn): vẫn render được tập đã có WAV cache, "
              "nhưng muốn tạo VO mới cần: python -m pip install piper-tts")
    else:
        print("[deps] piper-tts: có (tạo được VO mới offline)")
    return not missing_core


def download(url: str, dest: Path, expected: int | None) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "pov-local-studio-setup/1.0"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(part, "wb") as f:
            total = int(r.headers.get("Content-Length") or 0)
            done = 0
            last = -1
            while True:
                chunk = r.read(1024 * 1024)
                if not chunk:
                    break
                f.write(chunk)
                done += len(chunk)
                if total:
                    pct = int(done * 100 / total)
                    if pct >= last + 10 or done == total:
                        last = pct
                        print(f"    {dest.name}: {pct}% ({done / 1e6:.1f}/{total / 1e6:.1f} MB)", flush=True)
    except Exception as e:  # noqa: BLE001
        part.unlink(missing_ok=True)
        print(f"[LỖI] Tải {dest.name} thất bại: {e}")
        print(f"      Tải thủ công: {url}")
        print(f"      rồi lưu vào: {dest}")
        return False
    size = part.stat().st_size
    if expected and size != expected:
        print(f"[cảnh báo] {dest.name} có {size} byte (mong đợi {expected}) — vẫn dùng nếu file hợp lệ.")
    part.replace(dest)
    print(f"    {dest.name}: xong ({size / 1e6:.1f} MB, {time.time() - t0:.1f}s)")
    return True


def _fmt_size(n: int) -> str:
    return f"{n / 1e6:.1f} MB" if n >= 1_000_000 else f"{n / 1e3:.1f} KB"


def step_voice() -> bool:
    vdir = STUDIO / "voices"
    ok = True
    for name, remote, expected in VOICE_FILES:
        dest = vdir / name
        if dest.exists() and dest.stat().st_size > 0:
            print(f"[voice] có sẵn {name} ({_fmt_size(dest.stat().st_size)})")
            continue
        print(f"[voice] thiếu {name} → tải từ HuggingFace (rhasspy/piper-voices) ...")
        if not download(HF_BASE + remote, dest, expected):
            ok = False
    cfg = vdir / "vi_VN-vais1000-medium.onnx.json"
    if cfg.exists():
        try:
            json.loads(cfg.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            print(f"[LỖI] {cfg.name} không phải JSON hợp lệ: {e}")
            ok = False
    return ok


def step_fonts_cache() -> None:
    missing = [f for f in FONTS if not (STUDIO / "fonts" / f).exists()]
    if missing:
        print(f"[cảnh báo] thiếu font trong studio/fonts/: {', '.join(missing)} (font Be Vietnam Pro OFL nằm trong repo)")
    else:
        print("[fonts] Be Vietnam Pro: đủ 3 weight (OFL)")
    for d in (STUDIO / "build", STUDIO / "cache" / "tts", REPO / "renders"):
        d.mkdir(parents=True, exist_ok=True)
    n_wav = len(list((STUDIO / "cache" / "tts").glob("vo_*.wav")))
    print(f"[cache] {n_wav} WAV VO có sẵn trong studio/cache/tts/")


def step_verify() -> bool:
    ep = STUDIO / "episodes" / "pod1_tap1.json"
    if not ep.exists():
        print("[verify] bỏ qua: chưa có studio/episodes/pod1_tap1.json")
        return True
    print("[verify] chạy thử timeline + trộn audio (không encode video) ...")
    rc = subprocess.run([sys.executable, str(STUDIO / "render.py"), "episodes/pod1_tap1.json", "--no-render"]).returncode
    if rc != 0:
        print("[LỖI] bước chạy thử thất bại — xem thông báo phía trên.")
        return False
    return True


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Cài & kiểm tra môi trường POV Local Studio (0đ).")
    ap.add_argument("--install", action="store_true", help="Tự pip install thư viện còn thiếu")
    ap.add_argument("--no-verify", action="store_true", help="Không chạy thử timeline/audio")
    args = ap.parse_args(argv)

    print("== POV Local Studio · setup_local ==")
    step_check_python()
    if not step_deps(args.install):
        return 1
    voice_ok = step_voice()
    step_fonts_cache()
    if not args.no_verify and not step_verify():
        return 1
    if not voice_ok:
        print("[cảnh báo] Voice Piper chưa đủ file — vẫn render được tập có WAV cache, nhưng chưa tạo được VO mới.")
    print()
    print("[OK] Sẵn sàng. Bước tiếp theo (chạy từ thư mục gốc repo):")
    print("  python studio/render.py episodes/pod1_tap1.json --preview   # nháp 540x960")
    print("  python studio/render.py episodes/pod1_tap1.json             # full 1080x1920 → renders/pod1_tap1.mp4")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
