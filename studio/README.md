# POV Local Studio — engine 2.5D POV (ngân sách $0)

Engine dựng video **POV story 2.5D vector noir / motion comic** chạy hoàn toàn local: không GPU, không API trả phí, không phần mềm dựng phim ngoài. Một file JSON mô tả tập truyện → engine vẽ bối cảnh, chèn camera POV rung nhẹ + FX động, ghép voice Piper + SFX tự sinh, vẽ caption/HUD/rule card/choice card, encode MP4 1080×1920 @ 30fps.

**Nói thẳng về engine này:**
- **Không phải 3D** và **không phải AI video diffusion**. Đây là tranh vector vẽ bằng code (Pillow, supersample 2×) + camera affine (OpenCV) + lớp sáng additive (NumPy). Máy đích (i3-7100U, 3.9 GB RAM, HD 620, không GPU rời) không chạy nổi model diffusion/Blender ở mức dùng được — xem `../PLAN-30-NGAY-LOCAL-0D.md`.
- **Không có nhạc/âm thanh bản quyền**: voice Piper local, SFX + ambience + drone tổng hợp bằng NumPy.
- Chất lượng đến từ kịch bản, nhịp kể, bố cục cảnh, ánh sáng và âm thanh. Muốn 3D thật/AI video → Track B khi có máy khoẻ hoặc ngân sách.

---

## 1. Cài đặt (một lần)

Yêu cầu: Python 3.10+ (khuyến nghị 3.12), ~1.2 GB đĩa trống cho model voice (63 MB) + cache, chạy được trên máy 3.9 GB RAM.

```powershell
python studio/setup_local.py --install
```

Script sẽ:
1. Kiểm tra Python và thư viện (`pillow`, `numpy`, `scipy`, `opencv-python-headless`, `imageio-ffmpeg`, `piper-tts`); thiếu thì `pip install -r studio/requirements.txt`.
2. Tải voice Piper `vi_VN-vais1000-medium` (+ config + model card) từ HuggingFace `rhasspy/piper-voices` vào `studio/voices/` nếu chưa có.
3. Kiểm tra font Be Vietnam Pro (OFL) trong `studio/fonts/`.
4. Chạy thử `render.py episodes/pod1_tap1.json --no-render` (timeline + trộn audio, không encode).

Chạy lại lần sau không cần `--install` (chỉ kiểm tra): `python studio/setup_local.py`.

---

## 2. Lệnh thường dùng (chạy tại thư mục gốc repo)

| Lệnh | Kết quả |
|---|---|
| `python studio/render.py episodes/pod1_tap1.json --no-render` | Tạo `studio/build/<id>_timeline.json` + `<id>_audio.wav` để nghe thử; in timeline từng cảnh |
| `python studio/render.py episodes/pod1_tap1.json --preview` | Nháp 540×960, CRF 28, ultrafast, grain 5 → `studio/build/<id>_preview.mp4` |
| `python studio/render.py episodes/pod1_tap1.json` | Full 1080×1920, CRF 20, veryfast, grain 7 → `renders/<id>.mp4` |
| `python studio/render.py episodes/pod1_tap1.json --max-seconds 8 --out test.mp4` | Render thử N giây đầu (debug nhanh) |
| `python studio/render.py episodes/pod1_tap1.json --scale 0.75 --out renders/<id>_720.mp4` | 720×1280 khi cần nhẹ hơn |
| `python studio/render.py episodes/pod1_tap1.json --fps 24` | Đổi fps (mặc định 30) |
| `python studio/render.py episodes/pod1_tap1.json --force-tts` | Bỏ qua cache TTS, tổng hợp lại toàn bộ voice (cần Piper + model) |
| `--crf 18 --preset medium` | Bản đẹp hơn (chậm hơn); `--grain 0` để tắt film grain |

Episode có thể truyền dạng `pod1_tap1.json`, `episodes/pod1_tap1.json` hoặc đường dẫn đầy đủ.

---

## 3. Kết quả đo trên máy hiện tại

Máy: Intel Core i3-7100U (2 nhân/4 luồng) · 3.9 GB RAM · Intel HD Graphics 620 (1 GB) · Windows · Python 3.12.9 · Pillow 11.1.0 · NumPy 2.4.4 · OpenCV 4.13 · SciPy 1.17.1 · imageio-ffmpeg 0.8.2 · piper-tts 1.9.2.

| Hạng mục | Kết quả đo |
|---|---|
| Tập mẫu `pod1_tap1` | 8 cảnh · **71.5s** · 2144 frames @ 30fps |
| Vẽ nền 1 cảnh | 1.3–2.5s (8 painter) |
| Chuẩn bị timeline khi đã có cache WAV | ~0.1s |
| Tổng hợp TTS mới 20 câu (Piper, `length_scale` 2.10) | ~8.8s |
| Trộn audio (VO + SFX + ambience) | 1.6–2.1s → WAV 12.1 MB, stereo 44.1 kHz, dài 71.72s |
| Audio sau mix | peak 0.95 · RMS toàn bài −17.0 dBFS · VO −14…−18 dBFS · khoảng lặng giữa câu −24…−30 dBFS |
| Preview 540×960 | 240 frames đầu: 12.6s (~19 fps); cả tập 2144 frames: **108.9s (1 phút 49 giây), ~19.7 fps** → `pod1_tap1_preview.mp4` **13.0 MB** (13.6 MB thập phân), 71.47s |
| Full 1080×1920 | 75 frames thử: 15.1s (~5 fps); cả tập 2144 frames: **492.2s (8 phút 12 giây), ~4.4 fps** → `renders/pod1_tap1.mp4` **47.3 MB** (45.1 MiB) · 71.47s · H.264 High 1080×1920 30 fps 5130 kb/s + AAC 44.1 kHz stereo 160 kb/s · decode `-f null -` exit 0, đủ 2144 frames · mean volume −17.0 dB, max −0.5 dB |
| Kích thước repo (không tính model/MP4) | **≈ 3.8 MB** / 58 file (TTS cache 20 WAV 2.65 MB, font 0.4 MB, code + tài liệu) |

> Số đo thực tế từ log render, không ngoại suy. Máy/cấu hình khác sẽ cho số khác. Duyệt bằng `--preview` trước, full render chạy nền (đóng app nặng) hoặc đẩy GitHub Actions.

---

## 4. Cấu trúc thư mục

```
studio/
  episodes/pod1_tap1.json     # tập mẫu hoàn chỉnh (script + caption + SFX + rule + choice + HUD)
  povlib/
    art.py                    # Art canvas (vẽ vector supersample), gradient, FX layer builders, tay POV
    scenes.py                 # 8 painter của Pod 1 + registry PAINTERS
    ui.py                     # choice card, rule card, caption, HUD (Be Vietnam Pro)
    audio.py                  # Piper/edge TTS cache, SFX NumPy, mixer
    render.py                 # timeline, camera, FX, overlay composite, ffmpeg pipe, CLI
  render.py                   # wrapper CLI: python studio/render.py ...
  setup_local.py              # cài & kiểm tra môi trường local
  requirements.txt            # local (có piper-tts)
  requirements-ci.txt         # GitHub Actions (không Piper — dùng WAV cache)
  fonts/                      # Be Vietnam Pro (Bold/Regular/ExtraBold + OFL.txt)
  voices/                     # MODEL_CARD.txt + config JSON (model .onnx 63 MB tải bằng setup_local.py, không commit)
  cache/tts/                  # WAV voice đã cache theo hash — COMMIT để CI render không cần Piper
  build/                      # tạm: timeline.json, audio.wav, *_preview.mp4, log (không commit)
```

---

## 5. Viết một tập mới

Copy `episodes/pod1_tap1.json` thành `episodes/pod2_tap1.json` rồi sửa. Prompt chuyển script → JSON: `../kit/02-prompt-library.md` mục 10.

### 5.1 Cấu trúc JSON

```jsonc
{
  "id": "pod1_tap2",                       // tên file output: renders/pod1_tap2.mp4
  "title": "POV: ... — Phần 2",            // metadata title của MP4
  "fps": 30,
  "voice": {
    "engine": "piper",                     // hoặc "edge" (fallback online, xem mục 7)
    "model": "voices/vi_VN-vais1000-medium.onnx",
    "length_scale": 2.10, "noise_scale": 0.55, "noise_w_scale": 0.38,
    "sentence_silence": 0.25, "gain": 0.98
  },
  "pad_lead": 0.28, "vo_gap": 0.34, "pad_tail": 0.60,   // mặc định toàn tập (cảnh có thể ghi đè)
  "hud": {                                 // tuỳ chọn — bỏ nếu tập không có đồng hồ
    "label": "CÒN LẠI", "timer_start": 600, "battery": 12,
    "battery_text": "PIN 12%", "x": 56, "y": 300
  },
  "choice": {                              // bắt buộc: choice card cuối tập
    "question": "BẠN CHỌN A HAY B?", "show": 4.8,
    "a": ["QUAY LẠI", "Tìm mẹ"],           // [2 từ khoá in hoa, mô tả ngắn]
    "b": ["BƠI RA", "Chỗ ánh đèn"]
  },
  "scenes": [ /* đúng 8 phần tử — xem 5.2 */ ]
}
```

### 5.2 Mỗi cảnh (`scenes[]`)

| Trường | Ý nghĩa |
|---|---|
| `id` | Tên cảnh (hiện trong log) |
| `painter` | Tên hàm trong `PAINTERS` (`studio/povlib/scenes.py`) |
| `params` | (Tuỳ chọn) dict truyền vào painter — các painter hiện tại nhận `**kw` và bỏ qua; dùng khi bạn thêm tham số cho painter của mình |
| `cam` | Ghi đè camera: `zoom [z0,z1]` (≤ 1.10), `pan [x0,x1]`, `tilt [y0,y1]` (px thiết kế; dương = dịch cửa sổ nhìn sang phải/xuống), `shake` (≈1.5–3.5), `bob` (≈0.3–0.8), `ease` (`"inout"` mặc định) |
| `vo[]` | Danh sách câu voice: `{"text": "...", "cap": ["DÒNG 1 *TỪ KHOÁ*", "DÒNG 2"]}`. `cap` tuỳ chọn; có thể là chuỗi thường không có `cap` |
| `captions[]` | (Tuỳ chọn) caption thủ công không gắn VO: `{"t0": 1.0, "t1": 2.5, "text": "..."}` — thời gian tính theo giây cục bộ trong cảnh |
| `rule` | (Tuỳ chọn) rule card: `{"header": "TIN NHẮN • EM GÁI", "lines": ["MẸ KHÔNG CHỊU ĐI"], "at": 7.15, "dur": 3.05, "top_y": 310}` |
| `sfx[]` | `{"type": "<loại>", "gain": 0.2, "at": 0.0, "dur": ...}` + tham số riêng |
| `min_duration` | Thời lượng tối thiểu của cảnh (giây) |
| `pad_lead`, `vo_gap`, `pad_tail` | Ghi đè mặc định của tập cho riêng cảnh này |
| `freeze` | Mặc định `true` ở cảnh cuối: camera + FX đóng băng từ `total - choice.show` để choice card nổi bật trên khung tĩnh |

**Cách engine tính thời lượng:** mỗi câu VO dài `dur` giây (đo từ WAV); cảnh dài `max(min_duration, pad_lead + Σ(dur + vo_gap) − vo_gap + pad_tail)`. Sau đó **lượng tử hoá theo frame** (30 fps) để video và audio khớp tuyệt đối. Choice card hiện từ `total − choice.show` tới hết; caption ẩn khi choice card hiện; HUD ẩn khi rule card hiện; HUD đếm ngược theo `timer_start − thời gian toàn cục`.

**Caption:** mỗi phần tử `cap` là 1 màn hình caption, tự chia thời gian theo độ dài chữ (tỉ lệ với số ký tự) trong câu VO đó. Cú pháp: `\n` xuống dòng, `*...*` tô vàng `#FFD400`. Khuyến nghị 2 dòng, 2–3 từ/dòng, đúng 1 từ khoá vàng/dòng.

**SFX có sẵn** (`studio/povlib/audio.py`):

| Nhóm | Loại | Tham số thêm | Ghi chú |
|---|---|---|---|
| Liên tục | `rain`, `water`, `drone` | `drone`: `root` (Hz, mặc định 55); tất cả: `at`, `dur`, `gain`, `seed` | Có fade vào/ra; mặc định kéo tới hết cảnh |
| Liên tục | `heartbeat` (`bpm`), `tick` (`period`) | `at`, `dur`, `gain`, `seed` | Tim đập / tích tắc |
| Một lần | `thunder` (`length` 3.2), `knock` (`length` 1.6, `times` 3, `gap` 0.36), `ding` (`length` 1.3), `splash` (`length` 1.6), `whoosh` (`length` 0.7) | `at`, `gain`, `dur` | `whoosh` tự thêm khi choice card hiện |

**VO mới → nhớ commit WAV cache:** lần đầu chạy `--no-render` (local, có Piper) sẽ sinh `studio/cache/tts/vo_<hash>.wav`. `git add studio/cache/tts/` để GitHub Actions (không cài Piper) dùng lại đúng file đó. Sửa `text` → hash đổi → câu mới được tổng hợp; file cũ không ảnh hưởng (có thể xoá bớt cho gọn).

---

## 6. Thêm cảnh mới (painter)

Mở `studio/povlib/scenes.py`, viết hàm nhận `**kw` (hoặc tham số riêng) và trả về `{"base", "fxs", "cam"}`:

```python
def chungcu_hallway(light=1.0, **kw):
    a = Art(gradient=[(0.0, (10, 16, 20)), (0.55, (24, 34, 38)), (1.0, (8, 12, 14))])
    # ... vẽ hậu cảnh → trung cảnh → tiền cảnh bằng a.rect / a.poly / a.line / a.glow / a.text ...
    # A.draw_forearm_sleeve(...) + A.draw_hand_flashlight(...)  → bàn tay POV ở đáy khung
    base = a.finalize(vignette=0.6)          # ảnh (oh, ow, 3) uint8, đã gồm lề overscan
    fxs = [{"name": "rain", "layer": rain_layer(seed=3, density=0.8), "alpha": 0.7,
            "motion": (-60.0, 1800.0), "mod": ("steady",)}]
    cam = {"zoom": [1.03, 1.08], "pan": [0, 0], "tilt": [0, 20], "shake": 2.5, "bob": 0.6}
    return {"base": base, "fxs": fxs, "cam": cam}

PAINTERS["chungcu_hallway"] = chungcu_hallway
```

- Toạ độ vẽ theo **khung thiết kế 1080×1920**; `Art` tự nhân `ss=2` và `Art.finalize()` tự thêm lề `MARGIN=150px` mỗi phía (ảnh nền rộng hơn khung để camera pan/zoom/rung không lộ mép). Không tự crop/pad ảnh nền.
- API vẽ trong `Art`: `rect`, `rrect`, `ellipse`, `circle`, `poly`, `line`, `arc`, `pie`, `text`, `glow`, `blur_rect`. Màu dạng `(r, g, b)` hoặc `(r, g, b, a)` (RGBA blend).
- FX layer additive (cùng kích thước thiết kế 1080×1920, engine tự resize theo output): `rain_layer`, `shimmer_layer`, `radial_layer`, `cone_layer`, `blob_layer` trong `art.py`. Mỗi FX: `{"layer", "alpha", "motion": (dx_px_s, dy_px_s) | None, "mod": (...)}`.
- `mod` (điều biến cường độ): `("steady",)`, `("flicker", hz, depth)`, `("blink", hz, duty, min_k)`, `("flash", [times...], decay)`, `("pulse", hz, lo, hi)`.
- **Giới hạn camera** để không lộ mép: `zoom ≤ 1.10`; `|pan| ≤ 92 − (zoom−1)×540`; `|tilt| ≤ 163 − (zoom−1)×960` (px thiết kế). Ví dụ zoom 1.10 → |pan| ≤ 38, |tilt| ≤ 67.
- **Vùng an toàn:** chừa vùng caption (y ≈ 900–1120), HUD (x 56–526, y 300–500), rule card (y ≈ 310–560), choice card (y ≈ 1090–1500, đáy khung). Đặt chi tiết quan trọng tránh các vùng này hoặc chỉnh `cam`.
- Nhớ `del`/không giữ tham chiếu ảnh lớn giữa các lần chạy; engine đã tự `gc.collect()` sau mỗi cảnh.

Kiểm tra nhanh 1 cảnh mà không encode cả tập:

```powershell
python studio/render.py episodes/pod1_tap1.json --preview --max-seconds 3 --out studio/build/test_scene1.mp4
```

---

## 7. Voice Piper, cache & credit

- **Giọng:** `vi_VN-vais1000-medium` (Piper, 22.05 kHz, 1 speaker) — model card: `voices/MODEL_CARD.txt`; **license CC-BY 4.0** (dataset VAIS 1000: https://ieee-dataport.org/documents/vais-1000-vietnamese-speech-synthesis-corpus).
- **Credit bắt buộc trong mô tả mọi video:**
  `Giọng đọc: Piper TTS — giọng vi_VN-vais1000-medium (VAIS 1000, CC BY 4.0).`
- **Tuning đã đo trên `pod1_tap1`:** `length_scale` 2.10 (1.40 quá nhanh: 51.8s; 2.10 → 71.5s cho 20 câu), `vo_gap` 0.34, `pad_tail` 0.60, `noise_scale` 0.55, `noise_w_scale` 0.38, `sentence_silence` 0.25. Quan hệ length_scale → thời lượng là phi tuyến (test 2 câu: 1.0 → 5.38s; 1.4 → 5.84s; 1.9 → 7.51s; 2.2 → 8.80s) — đổi giọng/tốc độ thì đo lại.
- **Cache:** `studio/cache/tts/vo_<md5 14 ký tự>.wav`, key gồm text + engine + toàn bộ tham số voice. Có cache → không cần Piper/model (đây là lý do CI không cài `piper-tts`). `--force-tts` để tổng hợp lại.
- **Fallback `"engine": "edge"`** (tuỳ chọn, cần internet + `pip install edge-tts`): dùng `vi-VN-NamMinhNeural`, `rate -8%`; lưu ý **ToS của Microsoft chưa rõ ràng cho nội dung thương mại** — chỉ dùng thử nghiệm, không phải mặc định.
- **Muốn giọng khác?** Piper có nhiều voice miễn phí trong `rhasspy/piper-voices`; tải về `studio/voices/`, đổi `voice.model` trong JSON (và kiểm tra license của voice đó).

---

## 8. GitHub: render miễn phí bằng Actions

Repo đã kèm workflow `.github/workflows/render.yml`:
- **Tự chạy khi push** đụng tới `studio/episodes/**.json`, `studio/povlib/**.py`, `studio/render.py`, `studio/cache/tts/**.wav` hoặc chính workflow.
- **Chạy tay:** tab **Actions** → *Render episode* → **Run workflow** → nhập tên file trong `studio/episodes/` (vd `pod1_tap1.json`), tuỳ chọn *preview* (540×960, nhanh hơn).
- Runner `ubuntu-latest`, Python 3.12, cài `studio/requirements-ci.txt` (**không cài Piper** — dùng WAV cache đã commit), render bằng `--out`, upload **artifact** `render-<id>[-preview]` gồm MP4 + `timeline.json`, giữ **14 ngày**. Tóm tắt kích thước file ở trang Summary của run.
- **Lưu ý:** artifact hết hạn sau 14 ngày → tải MP4 về máy/Drive ngay, hoặc đăng YouTube, hoặc tạo GitHub Release thủ công để lưu lâu dài. Repo private dùng hạn mức phút Actions của GitHub Free (2.000 phút/tháng; 1 lần render full chỉ tốn vài phút); repo public thường không tính phí runner chuẩn — đối chiếu trang pricing hiện hành.
- **CI lỗi vì thiếu WAV?** Thông báo sẽ chỉ rõ câu VO chưa có cache → chạy local `python studio/render.py episodes/<id>.json --no-render`, `git add studio/cache/tts/`, commit, push.

### Đưa repo lên GitHub lần đầu

1. Tạo repo rỗng trên GitHub (không tick *Add a README*), ví dụ `pov-local-studio`.
2. Trong thư mục gốc dự án:

```powershell
git init
git add -A
git commit -m "POV Local Studio: engine 2.5D + tap 1 (0d)"
git branch -M main
git remote add origin https://github.com/<tài-khoản>/<tên-repo>.git
git push -u origin main
```

Lần push đầu, Git Credential Manager (hoặc trình duyệt) sẽ yêu cầu đăng nhập GitHub — **không dán token vào file/thông báo**. Nếu repo private, kiểm tra **Settings → Actions → General** cho phép Actions chạy.

> `.gitignore` đã loại `studio/build/`, `renders/*.mp4`, `studio/voices/*.onnx` (model 63 MB) và `*.mp3`; **giữ** `studio/cache/tts/*.wav` (20 file ≈ 2.7 MB) để CI render được ngay.

---

## 9. Compilation (ghép 4 tập)

Các tập full đều cùng codec (H.264 + AAC, 1080×1920, 30 fps) nên nối nhanh bằng `-c copy` (không mất chất lượng):

```powershell
# Tạo renders/_concat_pod1.txt, mỗi dòng: file 'pod1_tap1.mp4' (đường dẫn tương đối so với file list)
$ff = python -c "from imageio_ffmpeg import get_ffmpeg_exe; print(get_ffmpeg_exe())"
& $ff -y -f concat -safe 0 -i renders/_concat_pod1.txt -c copy renders/pod1_full.mp4
```

Trên bash/Linux/macOS: `"$(python -c 'from imageio_ffmpeg import get_ffmpeg_exe; print(get_ffmpeg_exe())')" -y -f concat -safe 0 -i renders/_concat_pod1.txt -c copy renders/pod1_full.mp4`.

Lưu ý: các tập phải cùng độ phân giải/fps/codec (đừng trộn bản preview 540×960 với bản full). Nếu lỗi timestamp, bỏ `-c copy` để ffmpeg encode lại (chậm hơn). Nên chèn 1 khung tiêu đề "Full Story" bằng cách thêm 1 file JSON ngắn hoặc dùng compilation nguyên bản 4 tập liền mạch.

---

## 10. Xử lý sự cố

| Triệu chứng | Cách xử lý |
|---|---|
| `Không thấy model Piper` | Chạy `python studio/setup_local.py` để tải lại `studio/voices/vi_VN-vais1000-medium.onnx(.json)` |
| `Chưa có WAV cache cho câu … và chưa cài piper-tts` | Chạy local có Piper: `python studio/setup_local.py --install` → `python studio/render.py episodes/<id>.json --no-render` → commit `studio/cache/tts/` |
| Console Windows lỗi tiếng Việt | Engine đã ép stdout UTF-8; nếu dùng terminal cũ, chạy `chcp 65001` trước |
| JSON lỗi cú pháp | File đọc bằng `utf-8-sig` (chấp nhận BOM); kiểm tra bằng `python -c "import json;json.load(open('studio/episodes/<id>.json',encoding='utf-8-sig'))"` |
| Render chậm / máy ì | Duyệt bằng `--preview`; full chạy nền, đóng trình duyệt/app nặng; hoặc dùng `--scale 0.75` / GitHub Actions |
| Video bị lệch tiếng | Kiểm tra `--fps` có đổi khác 30 không; audio luôn dài `total + 0.25s` và ffmpeg cắt `-shortest` |
| Preview bị lộ mép ảnh | Giảm `zoom`/`pan`/`tilt` trong `cam` của cảnh đó |
| `pip` báo "Ignoring invalid distribution ~orch…" | Cảnh báo vô hại khi có thư mục cũ trong site-packages |

---

## 11. Bản quyền & credit

| Thành phần | Nguồn | License | Ghi chú |
|---|---|---|---|
| Engine `povlib/` | Dự án này | — | Tự viết |
| Hình ảnh scene | Vẽ bằng code (`scenes.py`, `art.py`) | — | Không dùng ảnh/asset ngoài |
| Voice | Piper `vi_VN-vais1000-medium` (rhasspy/piper-voices) | **CC-BY 4.0** | **Bắt buộc credit** (mục 7) |
| SFX / ambience / drone | Tổng hợp NumPy (`audio.py`) | — | Không nhạc/âm thanh ngoài |
| Font | Be Vietnam Pro | SIL OFL 1.1 | Giữ `studio/fonts/OFL.txt` |
| Thư viện | Pillow, NumPy, SciPy, OpenCV, imageio-ffmpeg, Piper | mã nguồn mở | Không cần credit trong video |

Chi tiết chiến lược 30 ngày: `../PLAN-30-NGAY-LOCAL-0D.md` · quy trình từng tập: `../kit/04-episode-sop.md` · style: `../kit/01-style-bible.md`.
