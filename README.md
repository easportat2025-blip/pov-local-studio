# POV Local Studio — Bộ tài liệu + engine sản xuất (ngân sách $0)

**Ngày:** 19/12/2026 · **Trạng thái:** sẵn sàng bắt đầu Ngày 1 · **Ngân sách:** $0 (local, không subscription/API trả phí)

| File / thư mục | Nội dung | Dùng khi nào |
|---|---|---|
| [`PLAN-30-NGAY-LOCAL-0D.md`](PLAN-30-NGAY-LOCAL-0D.md) | **Kế hoạch đang dùng (Track 0Đ):** 30 ngày, $0, 3 pod × 4 tập, sản xuất local bằng engine 2.5D + Piper TTS + GitHub Actions; gate quyết định, KPI, lịch ngày, rủi ro, số liệu đo thực tế | Mở mỗi sáng để biết việc hôm nay |
| [`studio/README.md`](studio/README.md) | Hướng dẫn engine: cài đặt (`setup_local.py`), lệnh render preview/full, cấu trúc JSON tập, thêm painter, voice Piper + credit CC-BY 4.0, GitHub Actions, compilation, xử lý sự cố | Khi viết/sửa tập hoặc gặp lỗi kỹ thuật |
| [`studio/`](studio/) | Engine 2.5D POV local (`povlib/`), tập mẫu đã dựng sẵn `episodes/pod1_tap1.json` (71.5s, 8 cảnh), TTS cache, font Be Vietnam Pro (OFL), `setup_local.py`, workflow `.github/workflows/render.yml` | Mỗi tập |
| [`RESEARCH-3D-POV-STORY.md`](RESEARCH-3D-POV-STORY.md) | Báo cáo nghiên cứu thị trường 3D POV Story (988 dòng): kênh YouTube/TikTok, format viral, pipeline AI vs 3D truyền thống vs Hybrid, kinh tế & doanh thu, chính sách nền tảng, cơ hội 2026, nguồn tham khảo | Đọc phần 0 + phần 6 trước; tra cứu khi cần số liệu/nguồn |
| [`kit/README.md`](kit/README.md) | Hướng dẫn dùng bộ kit nội dung theo thứ tự (Track 0Đ) | Ngày 0–1 |
| [`kit/01-style-bible.md`](kit/01-style-bible.md) | Nhận diện kênh: cast "BẠN", bảng màu, quy tắc camera POV, phong cách vector noir local (mục 3.1), overlay, âm thanh, guardrail pháp lý | Trước Day 1 + mỗi tập mới |
| [`kit/02-prompt-library.md`](kit/02-prompt-library.md) | Prompt: ý tưởng series, script 8 cảnh, lời cho Piper, 12 công thức tiêu đề, caption/hashtag/mô tả có credit, prompt chuyển script → JSON engine (mục 10); prompt ảnh/video AI chỉ còn tham khảo | Mỗi tập |
| [`kit/03-seed-scripts.md`](kit/03-seed-scripts.md) | 3 kịch bản mẫu cho tập 1: Lũ quét miền Trung · Chung cư 402 · Cuộc gọi từ 10 phút sau | Day 1–2, Day 8, Day 15 |
| [`kit/04-episode-sop.md`](kit/04-episode-sop.md) | SOP sản xuất 1 tập local: script JSON → painter → voice/caption/SFX → preview/QA → render full/Actions → đăng bài → KPI | Mỗi tập |
| [`kit/05-kpi-tracker.csv`](kit/05-kpi-tracker.csv) | Bảng ghi KPI (copy thành `kpi-thang-1.csv` trước khi dùng) | Sau mỗi lần đăng (24h/72h) |
| [`kit/overlay/`](kit/overlay/overlay-spec.md) | 5 PNG overlay 1080×1920 tham chiếu + spec (engine đã tự vẽ overlay động tương đương) | Tham chiếu thiết kế |
| [`PLAN-30-NGAY-TRACK-A.md`](PLAN-30-NGAY-TRACK-A.md) | ⚠️ **Đã thay thế** — kế hoạch cũ ngân sách ≤ $100 (ElevenLabs, Kling, CapCut Pro); giữ để tham khảo chiến lược | Không dùng để lập ngân sách |

## Bắt đầu trong 30 phút

1. Chạy `python studio/setup_local.py --install` → `python studio/render.py episodes/pod1_tap1.json --preview` để xem tập mẫu đã dựng sẵn (540×960).
2. Đọc `PLAN-30-NGAY-LOCAL-0D.md` mục 1–2 và mục 5 (lịch Ngày 0), đánh dấu ngày bắt đầu.
3. Làm theo `kit/README.md` mục "Thứ tự sử dụng (lần đầu, Track 0Đ)".

> Lưu ý trung thực: engine tạo **POV motion comic 2.5D** (tranh vector + camera + FX + voice Piper + SFX NumPy), không phải video 3D và không phải AI video diffusion — vì máy hiện tại (i3-7100U, 3.9 GB RAM, không GPU rời) không chạy nổi các model đó. Format 60–90s, 8 cảnh, HUD/caption vàng/rule card/choice card A-B vẫn giữ nguyên như báo cáo nghiên cứu.
