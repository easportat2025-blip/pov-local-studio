# KẾ HOẠCH 30 NGÀY — TRACK 0Đ: POV LOCAL STUDIO (2.5D MOTION COMIC)

**Mục tiêu:** tìm ra 1 pod thắng và dựng bộ máy sản xuất tái sử dụng, với **ngân sách $0** — không subscription, không API trả phí, mọi video tạo local bằng engine nhẹ trong `studio/`.
**Thay thế:** `PLAN-30-NGAY-TRACK-A.md` (bản ngân sách ≤ $100: ElevenLabs, Kling, CapCut Pro, Nano Banana) — file cũ giữ lại để tham khảo chiến lược nội dung, **không dùng ngân sách đó nữa**.
**Nhân sự:** 1–2 người. **Thời gian:** bản đầy đủ ~12–18h/tuần; bản tối giản ~6–8h/tuần (mục 9).
**Ngày 0 = ngày bắt đầu.** Tài liệu đi kèm: `studio/` (engine + tập mẫu đã dựng), `kit/` (style bible, prompt, seed script, SOP, KPI, overlay), nền tảng lý thuyết: `RESEARCH-3D-POV-STORY.md`.

---

## 1. Vì sao Track 0Đ trông khác Track A?

| Hạng mục | Track A (cũ, $100) | Track 0Đ (đang dùng, $0) |
|---|---|---|
| Hình ảnh | Ảnh AI + image-to-video (Kling/Nano Banana) | **Vector noir 2.5D vẽ bằng code** (Pillow) + camera affine (OpenCV) + lớp FX cộng sáng |
| Chuyển động | Video AI 6–8s/clip | Pan/zoom/tilt + rung tay + nhấp nháy đèn + mưa/nước cuộn (motion comic) |
| Voice | ElevenLabs Starter $6/tháng | **Piper TTS local** — giọng `vi_VN-vais1000-medium` (CC-BY 4.0), cache WAV theo từng câu |
| Nhạc/SFX | Thư viện + tự thu | **Tổng hợp bằng NumPy** (mưa, nước, drone, tim đập, tích tắc, sấm, gõ cửa, ting, splash, whoosh) — không bản quyền |
| Edit/overlay | CapCut/Resolve + template tay | **Engine render sẵn**: caption vàng tự chia theo câu, HUD đếm ngược, rule card, choice card A/B, film grain, encode x264/AAC |
| Render | Máy cá nhân / tool cloud | Local (chạy nền) **hoặc** GitHub Actions (miễn phí) → artifact MP4 |
| Chi phí | $6–$46/tháng | **$0** |

**Nói thẳng về giới hạn (không tô hồng):**
- Đây **không phải video 3D** và **không phải AI video diffusion**. Máy hiện tại (i3-7100U 2 nhân/4 luồng, 3.9 GB RAM, Intel HD 620 1 GB, không GPU rời) không chạy nổi model diffusion/Blender ở mức dùng được.
- Sản phẩm là **POV motion comic**: tranh vector có chủ đích, bầu không khí noir (teal + amber), camera POV rung nhẹ, FX động, voice + SFX + chữ. Chất lượng "điện ảnh" đến từ nhịp kể, âm thanh và bố cục — không đến từ độ thực của render.
- Vẫn giữ **nguyên vẹn format đã nghiên cứu**: 60–90 giây, 8 cảnh, hook 3 giây có con số, HUD/rule card, caption 2–3 từ có từ khoá vàng `#FFD400`, kết bằng 2 lựa chọn 2 từ + choice card A đỏ / B teal.
- Nếu sau này muốn 3D thật hoặc AI video: đó là **Track B** — chỉ chuyển khi có máy khoẻ hơn hoặc doanh thu đầu tiên (gate Day 30).

---

## 2. Mục tiêu & KPI (mốc nội bộ — tự hiệu chỉnh sau tuần 1)

### 2.1 Đầu ra bắt buộc (Definition of Done)

- [ ] **3 pod × 4 tập = 12 Shorts** (60–90 giây), mỗi pod là mini-series có vote A/B và leo thang qua 4 phần.
- [ ] **2 compilation** "Full Story (Cả 4 Phần)" (4–6 phút) cho 2 pod tiềm năng nhất, đăng YouTube.
- [ ] **Repo `studio/` hoàn chỉnh**: engine + 12 file JSON tập + TTS cache + painter tái sử dụng + workflow GitHub Actions; bộ `kit/` cập nhật theo bài học thực tế.
- [ ] **1 báo cáo Day 30**: bảng xếp hạng 3 pod, pod thắng, lý do, kế hoạch tháng 2.
- [ ] (Stretch) **16–20 Shorts** nếu chạy đúng nhịp từ tuần 2.

### 2.2 KPI mục tiêu 30 ngày

| Nhóm | Chỉ số | Mục tiêu |
|---|---|---|
| Input | Số video đăng | ≥ 12 Shorts + 2 compilation |
| Input | Đúng lịch đăng | ≥ 85% số video đăng đúng khung giờ đã chốt |
| Input | Thời gian/video | Tập 1–2: ≤ 6h; từ tập 3: ≤ 3h; từ tập 8: ≤ 2h *(mục tiêu, chưa đo)* |
| Input | Chi phí/video | **$0** (ghi `cost_usd = 0` vào tracker; nếu có chi phí phát sinh phải ghi rõ) |
| Output | Tỷ lệ xem tiếp sau 3 giây (nếu nền tảng hiển thị) | ≥ 65% (mốc nội bộ) |
| Output | Tỷ lệ xem hết (completion) | ≥ 35% (mốc nội bộ) |
| Output | Comment / 1.000 view | ≥ 3 (mốc nội bộ) |
| Output | Share + Save / 1.000 view | ≥ 5 (mốc nội bộ) |
| Output | Follow / 1.000 view | ≥ 1 (mốc nội bộ) |
| Output | View / giờ sản xuất | Tăng dần qua 3 tuần; dùng để xếp hạng pod |
| Stretch | 1 video ≥ 200K view; hoặc +1.000 follower trong 30 ngày | — |

### 2.3 Quy tắc quyết định (gate)

- **Gate tuần 1 (Day 7) — chất lượng & nội dung, không phải mua tool:** đủ 4 tập P1 **và** có ít nhất 1 video ≥ 2.000 view hữu cơ trong 72h (hoặc tổng 4 tập ≥ 5.000 view). Đạt → giữ engine, đầu tư thêm thời gian vào painter/hook (không cần tiền). Không đạt → giữ nguyên engine $0, sửa hook 3 giây / nhịp cắt / tiêu đề trước khi sang P2.
- **Gate tuần 2 (Day 14) & tuần 3 (Day 21):** xếp hạng 3 pod theo **median view 72h**, **comment/1K view**, **completion** (hoặc retention 3s nếu không có completion). Pod thắng phải có **≥ 2 video nằm trong top 3 video cao nhất** — không kết luận từ 1 video.
- **Gate Day 22:** chọn **1 pod thắng** làm 4 tập tiếp (tập 5–8) + compilation. Không pod nào vượt trội → chọn pod có **view/giờ sản xuất** cao nhất, không đổi giữa chừng.
- **Gate Day 30:** quyết định tháng 2: (a) tiếp tục pod thắng bằng engine local, (b) chuyển series thắng sang Track B (3D/Blender hoặc thuê ngoài) — **chỉ khi** có ≥ 1 video ≥ 50K view hoặc doanh thu đầu tiên, hoặc (c) pivot pod mới. Không có gói trả phí nào để mua trong 30 ngày.

---

## 3. Ba pod thử nghiệm (giữ nguyên giả thuyết, điều chỉnh thi công local)

| Pod | Sub-niche | Giả thuyết cần kiểm chứng | Bối cảnh & cast | Hook tập 1 | Painter local |
|---|---|---|---|---|---|
| **P1 — "Lũ quét miền Trung"** | Sinh tồn thiên tai bản địa | Đồng hồ đếm ngược + bối cảnh Việt Nam tạo comment/"phe" mạnh nhất | Nhà cấp 4 ven đồi, mưa lũ; BẠN, mẹ, em gái (tin nhắn) | "Nước đã ngập tới đầu gối. Và cứ 10 phút, nó lại dâng thêm 1 mét." | **Đã có 8 painter cho tập 1** (`studio/povlib/scenes.py`) |
| **P2 — "Chung cư 402"** | Kinh dị đô thị + rule text | Tin nhắn số lạ + luật bí ẩn + twist vị trí căn hộ giữ chân tốt hơn horror thường | Chung cư cũ, hành lang đèn nhấp nháy; BẠN (bảo vệ), cô hộ dân, "số lạ" | "2:46 sáng. Số lạ nhắn: 'Đừng mở cửa căn 402 sau 2:47 sáng'." | Cần 4–6 painter mới (hành lang, cửa 402, màn hình tin nhắn, cầu thang/thang máy) |
| **P3 — "Cuộc gọi từ 10 phút sau"** | What-if / thriller thời gian | Twist "chính bạn gọi cho bạn" + mốc 10 phút tạo hook mạnh, ít phụ thuộc bối cảnh | Căn hộ nhỏ 23:50–00:07; BẠN, "BẠN tương lai" (giọng), shipper (giọng ngoài cửa) | "23:50. Điện thoại reo. Số hiển thị: chính bạn. 'Đừng ra khỏi nhà sau 10 phút nữa'." | Cần 4–6 painter mới (căn hộ, màn hình cuộc gọi, mắt mèo, hành lang, đồng hồ) |

**Quy tắc tiết kiệm công vẽ (quan trọng nhất của Track 0Đ):**
- Mỗi pod có **"bộ cảnh dùng lại"**: 4–6 painter cốt lõi; tập sau **tái dùng painter cũ** + đổi `params` (ánh sáng, mưa, màu trời), đổi `cam` (zoom/pan/tilt/shake), đổi FX và caption — chỉ thêm **tối đa 2 painter mới/tập**.
- P1 tập 1 đã có đủ 8 cảnh làm chuẩn. Tập 2–4 của P1 ưu tiên biến thể cảnh đã có (bếp, sân sau, cửa, đồi) thay vì vẽ mới hoàn toàn.
- Hệ thống tay POV (`draw_flashlight_hand`, `draw_phone_hand`, `draw_doorknob_hand` trong `studio/povlib/art.py`) dùng chung cho mọi pod → giữ nhận diện "BẠN" (hoodie xám, tay rám).

---

## 4. Máy hiện tại & số liệu đo (bằng chứng)

Máy: Intel Core i3-7100U (2 nhân/4 luồng), 3.9 GB RAM, Intel HD Graphics 620 (1 GB), ổ C: còn ~10.8 GB, không GPU rời; Python 3.12.9.

| Hạng mục | Kết quả đo | Ghi chú |
|---|---|---|
| Vẽ nền 1 cảnh (Pillow, supersample 2x) | 1.3–2.5 giây/cảnh | Đo trên 8 painter của `pod1_tap1` |
| Chuẩn bị timeline (cache TTS đủ) | ~0.1 giây | 8 cảnh · 71.5s · 2144 frames @30fps |
| Tổng hợp TTS mới toàn bộ 20 câu Piper | ~8.8 giây | Khi chưa có cache; sau đó đọc WAV cache |
| Trộn audio (VO + SFX + ambience) | 1.6–2.1 giây | WAV stereo 44.1 kHz, 71.7s |
| Preview 540×960 (CRF 28, ultrafast, grain 5) | 240 frames đầu: 12.6s (~19 fps); **cả tập (2144 frames): 108.9 giây (1 phút 49 giây), ~19.7 fps** | File `studio/build/pod1_tap1_preview.mp4`: 13.0 MB (13.6 MB thập phân), 71.47s |
| Full 1080×1920 (CRF 20, veryfast, grain 7) | 75 frames thử: 15.1s (~5 fps); **cả tập (2144 frames): 492.2 giây (8 phút 12 giây), ~4.4 fps** (log cảnh 8 ghi 4.5 fps) | File `renders/pod1_tap1.mp4`: **47.3 MB** (45.1 MiB) · 71.47s · H.264 High 1080×1920 30 fps (5130 kb/s) + AAC 44.1 kHz stereo 160 kb/s · decode `-f null -` exit 0, đủ 2144 frames · mean volume −17.0 dB, max −0.5 dB |
| Dung lượng repo (không tính model 63.2 MB và MP4) | **≈ 3.8 MB** (58 file: TTS cache 20 WAV 2.65 MB, font 0.4 MB, code + tài liệu) | Model Piper 63.2 MB tải riêng bằng `setup_local.py`; MP4 lấy từ artifact |

> Ghi chú: số đo thực tế, không ngoại suy. Cấu hình/phiên bản thư viện khác sẽ cho số khác. Khi bàn giao máy yếu: luôn duyệt bằng `--preview` trước, full render chạy nền hoặc đẩy GitHub Actions.

---

## 5. Lịch 30 ngày (bản đầy đủ)

### Tuần 0 — Ngày 0: Chuẩn bị (2–3h)

- [ ] `python studio/setup_local.py --install` → `python studio/render.py episodes/pod1_tap1.json --preview` (xem bản nháp tập 1 đã dựng sẵn).
- [ ] Tạo repo GitHub (private hoặc public) → push theo hướng dẫn trong `studio/README.md` → bật tab **Actions** → chạy `Render episode` với `pod1_tap1.json` → tải artifact kiểm tra.
- [ ] Tạo kênh TikTok + YouTube (tên/handle/bio/avatar theo `kit/01-style-bible.md`; kiểm tra handle còn trống).
- [ ] Copy `kit/05-kpi-tracker.csv` → `kpi-thang-1.csv`; chốt lịch đăng **20:00 hằng ngày** (giờ Việt Nam) cho Short, compilation **12:00** hôm sau. Ghi vào lịch điện thoại.
- [ ] Ghi chú credit voice CC-BY 4.0 vào file mô tả chung của kênh (mẫu ở `studio/README.md`).

### Tuần 1 — Ngày 1–7: Pod 1 (Lũ quét miền Trung)

| Ngày | Việc chính | Đầu ra |
|---|---|---|
| 1 | Rà tập 1 đã dựng sẵn (`pod1_tap1.json`): xem preview, sửa lời/caption/nhịp nếu cần. Viết script JSON tập 2–4 (prompt #2 trong `02-prompt-library.md` + seed P1; tập ≥ 2 mở bằng kết quả vote tập trước). Lên danh sách cảnh tái dùng + tối đa 2 painter mới/tập | 3 script JSON + danh sách painter |
| 2 | Chốt tập 1: render full (nền/Actions), QA 10 mốc (hook 3s, caption, twist cảnh 6, rule card, choice card), mô tả + credit voice. Bắt đầu tập 2 (painter mới + VO + preview) | Tập 1 bản cuối + tập 2 preview |
| 3 | **20:00 đăng tập 1** (TikTok + Shorts, pinned comment vote). Render full + QA tập 2 | Tập 1 live, tập 2 cuối |
| 4 | Đăng tập 2. Sản xuất tập 3. Ghi KPI 24h tập 1 | Tập 2 live, tập 3 cuối |
| 5 | Đăng tập 3. Sản xuất tập 4 | Tập 3 live, tập 4 cuối |
| 6 | Đăng tập 4. Ghép compilation P1 (4 tập, ffmpeg concat — lệnh trong `studio/README.md`), đăng YouTube 12:00 hôm sau (hoặc sáng Day 7) | Tập 4 live + compilation |
| 7 | **Gate tuần 1:** điền KPI 72h cả 4 tập; xem retention/comment; chốt 3 điều học + 3 điều sửa cho P2 (hook, nhịp, hình) | Biên bản gate 1 |

### Tuần 2 — Ngày 8–14: Pod 2 (Chung cư 402)

| Ngày | Việc chính | Đầu ra |
|---|---|---|
| 8 | Viết 4 script P2 (seed script 2 + prompt); chốt 4–6 painter cốt lõi; dựng thử painter hành lang + màn hình tin nhắn | 4 script JSON + painter nền |
| 9 | Sản xuất tập 1 P2 (áp dụng bài học tuần 1) | Tập 1 bản cuối |
| 10 | Đăng tập 1 P2. Sản xuất tập 2 | Tập 1 live, tập 2 cuối |
| 11 | Đăng tập 2 P2. Sản xuất tập 3 | Tập 2 live, tập 3 cuối |
| 12 | Đăng tập 3 P2. Sản xuất tập 4 | Tập 3 live, tập 4 cuối |
| 13 | Đăng tập 4 P2. Làm compilation P2 (nếu P2 có tiềm năng) | Tập 4 live + compilation |
| 14 | **Gate tuần 2:** cập nhật KPI tất cả video; xếp hạng P1 vs P2; ghi chú hook nào (số / rule / twist) giữ chân nhất | Biên bản gate 2 |

### Tuần 3 — Ngày 15–21: Pod 3 (Cuộc gọi từ 10 phút sau)

| Ngày | Việc chính | Đầu ra |
|---|---|---|
| 15 | Viết 4 script P3 (seed script 3 + prompt); chốt 4–6 painter (căn hộ, màn hình cuộc gọi, mắt mèo, hành lang) | 4 script JSON + painter nền |
| 16 | Sản xuất tập 1 P3 | Tập 1 bản cuối |
| 17 | Đăng tập 1 P3. Sản xuất tập 2 | Tập 1 live, tập 2 cuối |
| 18 | Đăng tập 2 P3. Sản xuất tập 3 | Tập 2 live, tập 3 cuối |
| 19 | Đăng tập 3 P3. Sản xuất tập 4 | Tập 3 live, tập 4 cuối |
| 20 | Đăng tập 4 P3. (Tuỳ chọn) đăng lại compilation P1 với tiêu đề khác để test hook | Tập 4 live |
| 21 | **Gate tuần 3:** xếp hạng cả 3 pod theo mục 2.3; chọn pod thắng cho tuần 4 | Biên bản gate 3 + pod thắng |

### Tuần 4 — Ngày 22–30: Scale pod thắng + đóng gói

| Ngày | Việc chính | Đầu ra |
|---|---|---|
| 22 | Chốt pod thắng; viết 4 script tập 5–8 (leo thang từ kết quả vote thật của tập 1–4); tận dụng tối đa bộ cảnh + painter đã có | 4 script mới |
| 23 | Sản xuất tập 5 | Tập 5 cuối |
| 24 | Đăng tập 5. Sản xuất tập 6 | Tập 5 live, tập 6 cuối |
| 25 | Đăng tập 6. Sản xuất tập 7 | Tập 6 live, tập 7 cuối |
| 26 | Đăng tập 7. Sản xuất tập 8 | Tập 7 live, tập 8 cuối |
| 27 | Đăng tập 8. Compilation "Full Story (Cả 8 Phần)" 8–10 phút + long-form YouTube | Tập 8 live + compilation |
| 28 | Tổng hợp KPI 30 ngày; tính điểm từng pod; viết báo cáo Day 30 | Báo cáo quyết định |
| 29 | Đóng gói "POV Starter Kit v1" (repo `studio/` + kit + 1 seed script) làm lead magnet/chia sẻ; bán là tuỳ chọn, không bắt buộc | Landing/post + file kit |
| 30 | Lên kế hoạch tháng 2; dọn `studio/build/`, `renders/` cũ (giữ artifact trên GitHub); đánh dấu việc lặp lại/tự động hoá được | Kế hoạch tháng 2 |

---

## 6. Quy trình 1 tập local (tóm tắt — chi tiết ở `studio/README.md` & `kit/04-episode-sop.md`)

| Bước | Thời gian mục tiêu (đã quen) | Ghi chú |
|---|---|---|
| 1. Script JSON 8 cảnh | 20–30' | Sửa trực tiếp `studio/episodes/<id>.json`; hook 3s có số; 2 lựa chọn 2 từ |
| 2. Bối cảnh/painter | 0–90' | Tái dùng tối đa; 0–2 painter mới; xem nhanh bằng `--preview` |
| 3. VO + caption | 5–15' | Sửa text → Piper tự cache WAV theo hash; nghe lại `studio/build/<id>_audio.wav`; caption `*từ khoá*` = vàng |
| 4. SFX | 0–5' | Chọn trong JSON: `rain, water, drone, heartbeat, tick, thunder, knock, ding, splash, whoosh` |
| 5. Preview + QA | 5–10' | 540×960; duyệt 9 mốc: 8 cảnh + choice card; sửa caption/tràn chữ/che khuất |
| 6. Render full | ~0' người + vài phút máy | Chạy nền `render.py` hoặc push GitHub → Actions artifact |
| 7. Publish + log KPI | 10' | 20:00; pinned comment vote; điền tracker |
| **Tổng** | **~2–3h** (tập đầu ~1 ngày) | Mục tiêu nội bộ, tự hiệu chỉnh theo log thời gian thực |

**Lệnh chính (chạy tại thư mục gốc repo):**
```
python studio/setup_local.py --install                               # lần đầu
python studio/render.py episodes/pod1_tap1.json --preview            # nháp 540x960
python studio/render.py episodes/pod1_tap1.json --no-render          # chỉ timeline + audio để nghe thử
python studio/render.py episodes/pod1_tap1.json                      # full → renders/pod1_tap1.mp4
git add -A && git commit -m "tap 2" && git push                      # GitHub Actions render + artifact
```

---

## 7. Ngân sách $0

| Khoản | Dùng gì | Chi phí | Điều kiện / lưu ý |
|---|---|---|---|
| Hình ảnh & render | Python + Pillow + OpenCV + NumPy + SciPy + imageio-ffmpeg (kèm sẵn ffmpeg) | $0 | Mã nguồn mở; chạy local |
| Voice | Piper TTS + giọng `vi_VN-vais1000-medium` | $0 | **CC-BY 4.0 — bắt buộc ghi attribution** trong mô tả video + `studio/voices/MODEL_CARD.txt` |
| SFX / ambience | Tổng hợp NumPy trong `studio/povlib/audio.py` | $0 | Không bản quyền, không nhạc trending |
| Font | Be Vietnam Pro (3 weight) | $0 | OFL — `studio/fonts/OFL.txt` |
| Kho & CI | GitHub repo + Actions + artifact | $0 | Gói GitHub Free: repo private có hạn mức phút/tháng, repo public thường không tính phí runner chuẩn (đối chiếu trang pricing hiện hành); artifact giữ 14 ngày |
| Voice fallback (tuỳ chọn) | `edge-tts` | $0 | Cần internet; **ToS Microsoft chưa rõ cho nội dung thương mại** → chỉ dùng thử, không mặc định |
| Edit | Engine render sẵn | $0 | Không cần CapCut Pro/Resolve |
| **Tổng tiền mặt** | | **$0** | |

**Chi phí ẩn (phi tiền mặt):** thời gian người; điện chạy máy khi render full; ổ C: còn ~10.8 GB → repo + model 63 MB + TTS cache 2.7 MB + vài bản render < 150 MB; nhớ xoá `studio/build/*_audio.wav` cũ khi không cần. **Không mua gói năm, không đăng ký dùng thử tool trả phí, không nhập thẻ.**

---

## 8. Cách đo & báo cáo

- **Ghi số ở 24h và 72h** sau khi đăng (TikTok Studio + YouTube Studio). Chỉ số nào nền tảng không hiển thị → ghi `n/a`, **không tự bịa**.
- **Chỉ số bắt buộc:** views 24h/72h, retention 3s hoặc "viewed vs swiped away", avg view %, completion %, comments, shares, saves, followers gained, chi phí (`cost_usd = 0`), giờ làm.
- **Tính phái sinh:** `comment_rate = comments / views × 1000`; `share_save_rate = (shares + saves) / views × 1000`; `views_per_hour = views_72h / hours_spent`.
- **Xếp hạng pod:** tổng điểm = hạng median view 72h + hạng comment_rate + hạng completion (hoặc views_per_hour nếu thiếu completion). Ghi rõ cách tính trong báo cáo Day 30.
- **Chụp màn hình** đường retention của 3 video top và 3 video bottom — bằng chứng chính cho quyết định.

---

## 9. Bản tối giản (~6–8h/tuần)

- **Nhịp:** 2 video/tuần (thứ 3 & thứ 7 lúc 20:00) × 6 tuần = 12 video; tuần 1–2 P1, tuần 3–4 P2, tuần 5–6 P3; compilation làm sau khi xong 3 pod.
- **Bỏ:** A/B test tiêu đề, đóng gói kit tháng 1, long-form riêng.
- **Giữ nguyên:** 3 pod, cùng tiêu chí gate, cùng KPI tracker, ngân sách $0.

---

## 10. Rủi ro & phương án dự phòng

| Rủi ro | Dấu hiệu | Phương án |
|---|---|---|
| Máy yếu, treo khi render full | Render chậm, nóng máy, hết RAM | Duyệt bằng `--preview`; full render chạy nền (đóng app nặng), hoặc push GitHub → Actions; cần gấp thì `--scale 0.75 --out ...` (720×1280) |
| Hình 2.5D bị chê "không giống 3D" | Comment "tranh vẽ / không phải 3D" | Không giả mạo 3D: định vị "POV story kể bằng tranh động / motion comic"; bù bằng nhịp kể, âm thanh, camera, twist; trả lời lịch sự, ghi nhận |
| Video bị gắn nhãn AI/inauthentic | Cảnh báo trong Studio, reach tụt | Khai báo AI (voice TTS) đầy đủ; nhấn mạnh kịch bản gốc; tăng chi tiết Việt Nam; tránh template y hệt |
| Piper đọc sai từ hiếm/địa danh | Nghe lại WAV thấy sai | Viết phiên âm/thay từ đồng nghĩa trong `text` VO; nghe lại trước khi render; giữ 1 giọng cố định |
| Hết hạn mức Actions / artifact hết hạn 14 ngày | Không chạy được workflow, link tải mất | Repo public hoặc render local; tải artifact về máy/Drive ngay; bản lưu lâu dài đăng YouTube hoặc GitHub Release |
| Quên attribution CC-BY 4.0 | Thiếu credit trong mô tả | Dán mẫu credit cố định vào mô tả mọi video + README kênh |
| Cầu toàn, không dám đăng | Tập 1 quá 1 ngày | Timebox: hết giờ → đăng bản hiện có; **đăng đúng hạn > hoàn hảo** |
| Không pod nào nổi sau 30 ngày | Tất cả < 5K view | Không mất tiền: đã có 12 video + engine + kit + dữ liệu; thử pod mới hoặc chuyển Track B khi đủ điều kiện |
| Bản quyền | Dùng nhầm nhạc/asset lạ | Chỉ dùng SFX tự sinh, font OFL, voice CC-BY 4.0, truyện gốc; không nhân vật thương hiệu, không người thật |

---

## 11. Checklist nghiệm thu cuối tháng

- [ ] ≥ 12 Shorts + 2 compilation đã đăng, đúng nhịp ≥ 85%.
- [ ] `kpi-thang-1.csv` đầy đủ 24h/72h cho mọi video; có ảnh chụp retention top/bottom.
- [ ] Báo cáo Day 30: bảng xếp hạng 3 pod, pod thắng, 5 bài học, quyết định tháng 2.
- [ ] Repo `studio/` chứa đủ 12 episode JSON + painter + TTS cache; `setup_local.py` chạy sạch trên máy mới; workflow Actions render thành công.
- [ ] Tổng chi tiền mặt = **$0**; credit voice CC-BY 4.0 có trong mô tả mọi video.
- [ ] `kit/` được cập nhật từ bài học thực tế (style bible, SOP, prompt).
