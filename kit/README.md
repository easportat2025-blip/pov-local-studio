# KIT THỬ NGHIỆM — 3D POV STORY (Track 0Đ)

Bộ kit này là phần nội dung đi kèm [`../PLAN-30-NGAY-LOCAL-0D.md`](../PLAN-30-NGAY-LOCAL-0D.md) (kế hoạch đang dùng, **ngân sách $0**) và nền tảng lý thuyết [`../RESEARCH-3D-POV-STORY.md`](../RESEARCH-3D-POV-STORY.md).
Phần sản xuất video nằm trong [`../studio/`](../studio/README.md): engine 2.5D POV local, tập mẫu `pod1_tap1.json`, TTS Piper, SFX NumPy, workflow GitHub Actions.
Mục tiêu: giúp bạn ra **tập 1 trong 48 giờ đầu** và giữ đúng nhịp 4 tuần — **không tốn đồng nào**.

> `PLAN-30-NGAY-TRACK-A.md` (bản ngân sách ≤ $100, CapCut/Kling/ElevenLabs) đã bị thay thế; prompt ảnh/video AI trong `02-prompt-library.md` chỉ còn là **tài liệu tham khảo** cho tương lai (Track B), không bắt buộc cho Track 0Đ.

## Có gì trong kit

| File | Dùng để làm gì | Dùng khi nào |
|---|---|---|
| `01-style-bible.md` | Nhận diện kênh: cast "BẠN", bảng màu, quy tắc camera POV, overlay, âm thanh, guardrail | Đọc 1 lần trước Day 1; mở lại mỗi khi làm tập mới |
| `02-prompt-library.md` | Prompt copy-paste: ideation, script 8 cảnh, lời cho Piper, title/hook, caption/hashtag/mô tả có credit, chuyển script → JSON engine (mục 10) | Mỗi tập (mục 1–2, 6–8, 10 dùng ngay; mục 3–5 ảnh/video AI chỉ tham khảo) |
| `03-seed-scripts.md` | 3 kịch bản mẫu hoàn chỉnh cho tập 1 của 3 pod (P1/P2/P3) — P1 đã có bản JSON chạy được trong `studio/episodes/pod1_tap1.json` | Day 1–2 và Day 8, Day 15 |
| `04-episode-sop.md` | SOP từng bước cho 1 tập theo engine local + checklist đăng bài + quy tắc retry | Mỗi tập |
| `05-kpi-tracker.csv` | Bảng ghi KPI (mở bằng Excel/Google Sheets, lưu bản sao `kpi-thang-1.csv`) | Sau mỗi lần đăng (24h, 72h) |
| `overlay/` | 5 PNG trong suốt 1080×1920 + spec + script tạo lại (engine đã vẽ overlay động tương đương; PNG dùng khi cần template ngoài) | Tham chiếu thiết kế |

## Thứ tự sử dụng (lần đầu, Track 0Đ)

1. **Cài & kiểm tra môi trường** (10 phút): `python studio/setup_local.py --install` → `python studio/render.py episodes/pod1_tap1.json --preview`.
2. **Đọc** `01-style-bible.md` (10 phút) — nắm cast, màu, quy tắc hook/choice card.
3. **Xem tập mẫu đã dựng sẵn**: `studio/episodes/pod1_tap1.json` + `studio/README.md` (cách sửa lời, caption, painter, VO).
4. **Viết 4 script Pod 1** (60 phút): dùng seed script P1 trong `03-seed-scripts.md` làm tập 1; prompt #2 cho tập 2–4.
5. **Sản xuất tập 1** theo `04-episode-sop.md`; ghi thời gian + chi phí thực tế ($0).
6. **Đăng 20:00** (kèm credit voice CC-BY 4.0 trong mô tả) và điền `kpi-thang-1.csv` sau 24h/72h.

## Quy ước thư mục (Track 0Đ)

```
studio/
  episodes/        # JSON từng tập: pod1_tap1.json, pod1_tap2.json, pod2_tap1.json ...
  povlib/          # engine: art.py (vẽ), scenes.py (painter từng cảnh), ui.py, audio.py, render.py
  cache/tts/       # WAV voice Piper đã cache (commit để CI không cần Piper)
  fonts/           # Be Vietnam Pro (OFL)
  voices/          # MODEL_CARD + config; model .onnx 63 MB tải bằng setup_local.py (không commit)
  build/           # tạm: audio.wav, timeline.json, preview.mp4 (không commit)
renders/           # MP4 full (không commit; lấy từ GitHub Actions artifact/Release)
kit/               # tài liệu nội dung + KPI tracker
assets/            # (tuỳ chọn) ảnh reference/ý tưởng ngoài engine — không bắt buộc
  _licenses/       # lưu license/credit asset nếu có dùng thêm
kpi-thang-1.csv    # bản sao KPI tracker của bạn
```

## Nguyên tắc bất di bất dịch

- **Hook trong 1–3 giây đầu**, có con số cụ thể (10 phút, 2:47, 10 mét...).
- **Mỗi video 60–90 giây** (không dưới 60s nếu muốn ăn TikTok Creator Rewards).
- **Mỗi tập mở bằng kết quả vote tập trước** (từ tập 2), kết bằng **2 lựa chọn 2 từ** + card A/B.
- **Không dùng nhân vật có bản quyền, không giả người thật, không rip asset game.** Cast gốc là tài sản.
- **Khai báo nội dung AI** (voice TTS, hình vẽ bằng AI/code) theo chính sách từng nền tảng; **ghi credit voice CC-BY 4.0** trong mô tả.
- **Tiết kiệm công vẽ:** tái dùng cảnh/painter tối đa; tối đa 2 painter mới/tập.
- **Đăng đúng hạn > hoàn hảo.** Timebox 3h/video từ tập 3.
