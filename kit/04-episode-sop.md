# SOP SẢN XUẤT 1 TẬP LOCAL (Track 0Đ — 60–90 giây, $0)

Quy trình chuẩn cho mọi tập trong 30 ngày với engine `studio/` (2.5D POV vector noir + Piper TTS + SFX NumPy). Mục tiêu: **từ tập 3 trở đi ≤ 3 giờ/tập**; tập đầu ≤ 6 giờ (chưa tính thời gian render chạy nền). Chi tiết lệnh & cấu trúc JSON: `../studio/README.md`.

---

## 0. Trước khi bắt đầu (2 phút)

- [ ] Mở `01-style-bible.md` (cast, màu, quy tắc camera, credit voice) và JSON tập.
- [ ] Xác nhận **bối cảnh tái dùng + tối đa 2 painter mới**; không thêm nhân vật/bối cảnh ngoài kế hoạch pod.
- [ ] Ghi giờ bắt đầu vào tracker (cột `hours`).

---

## 1. Script & breakdown (20–30 phút)

- [ ] Dùng prompt #2 (`02-prompt-library.md`) hoặc chỉnh seed script (`03-seed-scripts.md`).
- [ ] Đủ **8 cảnh**, 15–22 câu VO (~60–90 giây sau khi render); hook 3 giây đầu có số/mốc thời gian.
- [ ] Tập ≥ 2: **cảnh 1 mở bằng kết quả vote tập trước** ("Bạn đã chọn A..." / "Bạn đã chọn B...").
- [ ] Twist ở cảnh 6–7; cảnh 8 dẫn vào 2 lựa chọn 2 từ; không giải quyết mâu thuẫn.
- [ ] Ghi rõ cảnh nào có overlay gì: `hud` (toàn tập nếu có), `rule` (cảnh tin nhắn/luật), `choice` (tự hiện cuối tập).
- [ ] **Xong:** tạo/sửa `studio/episodes/<podN_tapM>.json` (copy `pod1_tap1.json` làm mẫu; prompt #10 giúp chuyển script → JSON).

---

## 2. Bối cảnh / painter (0–90 phút)

- [ ] Mở `studio/povlib/scenes.py`, xem danh sách painter trong `PAINTERS`. **Tái dùng tối đa**: đổi `params` (nếu painter hỗ trợ), `cam` (zoom/pan/tilt/shake/bob), `sfx`, caption.
- [ ] Painter mới (tối đa 2/tập): vẽ theo bố cục 3 lớp (hậu cảnh → trung cảnh → tiền cảnh + tay POV), tông teal + amber, chừa vùng trống cho caption (y ≈ 900–1120) và choice card (đáy khung) — xem `01-style-bible.md` mục 3.1.
- [ ] Dùng lại hàm tay POV trong `studio/povlib/art.py` (`draw_flashlight_hand`, `draw_phone_hand`, `draw_doorknob_hand`) để giữ nhận diện "BẠN".
- [ ] Xem nhanh 1 cảnh: `python studio/render.py episodes/<id>.json --preview --max-seconds <giây> --out studio/build/test.mp4` hoặc mở ảnh tĩnh từ script kiểm tra.
- **Kiểm tra nhanh painter:** không có tay biến dạng/chồng nét lạ, không có vật thể đè lên vùng caption, đèn/ánh sáng đủ tách chủ thể khỏi nền, mép khung không lộ khoảng trắng khi camera zoom 1.10.

---

## 3. Voice + caption + SFX (5–20 phút)

- [ ] Viết `vo[].text` kiểu Piper: câu ngắn 8–18 từ, đủ dấu, không thẻ `<break>`; số/giờ viết bằng chữ nếu giọng đọc sai.
- [ ] Viết `vo[].cap`: 1–2 dòng, mỗi dòng 2–3 từ, IN HOA có dấu, đúng **một** `*từ khoá*` mỗi dòng (engine tô vàng `#FFD400`). Tổng caption khớp số câu VO.
- [ ] Chạy `python studio/render.py episodes/<id>.json --no-render` → nghe `studio/build/<id>_audio.wav`:
  - [ ] Từ nào đọc sai → viết phiên âm/đổi từ đồng nghĩa trong `text` (cache theo hash, sửa xong tự tổng hợp lại).
  - [ ] Tổng thời lượng 60–90 giây (xem dòng `[timeline]`).
  - [ ] Khoảng lặng trước twist đủ lâu (tăng `vo_gap`/`pad_lead` của cảnh đó nếu cần).
- [ ] Chọn `sfx` trong JSON: `rain, water, drone, heartbeat, tick, thunder, knock, ding, splash, whoosh` (ghi đè `gain`, `at`, `dur`; continuous: `rain/water/drone/heartbeat/tick`; one-shot: còn lại).
- [ ] `rule` (nếu có): tiêu đề ngắn + 1–2 dòng luật, `at`/`dur` để không nuốt caption/HUD (HUD tự ẩn khi rule hiện).

---

## 4. Preview + QA (5–10 phút)

- [ ] Chạy `python studio/render.py episodes/<id>.json --preview` → `studio/build/<id>_preview.mp4` (540×960, 30 fps).
- [ ] Duyệt tối thiểu 10 mốc: 8 cảnh + lúc rule card hiện + 4 giây cuối (choice card). Kiểm:
  - [ ] Hook 3 giây đầu không tua được; chữ không tràn/không bị che.
  - [ ] Caption hiện đúng lúc VO, đúng từ vàng; HUD đếm ngược đúng (nếu có); rule card đọc kịp.
  - [ ] Cảnh cuối đứng yên + choice card A đỏ / B teal hiện tới hết; camera không lộ mép ảnh.
  - [ ] Âm thanh: VO rõ, không clip, không tiếng lạ.

### Bảng lỗi thường gặp & cách sửa (thay cho "retry clip" của Track A)

| Lỗi | Sửa ngay |
|---|---|
| Caption dài tràn khung / xuống dòng xấu | Rút còn 2–3 từ/dòng, tối đa 2 dòng; tách thêm 1 caption chunk |
| VO đọc sai tên/địa danh/số | Viết phiên âm hoặc đổi từ trong `text`; chạy lại `--no-render` để nghe |
| Cảnh bị caption/choice che mất chi tiết chính | Đổi `cam` (tilt/zoom) hoặc dời chi tiết trong painter lên vùng an toàn |
| Cảnh quá tối / chìm chi tiết | Tăng `glow` trong painter hoặc giảm `vignette` khi `finalize` |
| Camera lộ mép ảnh khi zoom/pan | Giảm `zoom` tối đa ≤ 1.10, giảm `pan`/`tilt` (giới hạn trong `art.py` MARGIN) |
| Cảnh lặp lại nhàm | Đổi `cam`, `sfx`, thêm FX layer (mưa/đèn/nước) trước khi nghĩ tới vẽ mới |
| Tổng thời lượng < 60s hoặc > 90s | Thêm/bớt câu VO hoặc tăng `vo_gap`/`pad_tail`; không kéo dài cảnh rỗng |
| Vẫn chưa ổn sau 2 lần preview | Chốt bản hiện có nếu lỗi nhỏ; **không mắc kẹt** — đăng đúng hạn > hoàn hảo |

---

## 5. Render full (tự động)

- [ ] **Cách A (local):** `python studio/render.py episodes/<id>.json` → `renders/<id>.mp4` (1080×1920, CRF 20, veryfast, grain 7, AAC 160k). Chạy nền, đóng app nặng; theo dõi dòng `[scene ...]` và `[done]`.
- [ ] **Cách B (GitHub):** `git add -A && git commit -m "tap <N>" && git push` → tab **Actions** → `Render episode` tự chạy (hoặc bấm *Run workflow*, nhập `<id>.json`) → tải MP4 ở **Artifacts** (giữ 14 ngày; tải về ngay).
- [ ] Trước khi push: chắc chắn các WAV mới trong `studio/cache/tts/` đã được `git add` (CI không cài Piper — thiếu WAV sẽ báo lỗi rõ ràng).
- [ ] (Tuỳ chọn) Đưa bản cuối lên GitHub Release để lưu lâu dài và có link tải ổn định.

---

## 6. Kiểm tra cuối (5 phút — Definition of Done)

- [ ] 3 giây đầu có hook + con số/mốc thời gian.
- [ ] Tập ≥ 2 mở bằng kết quả vote tập trước.
- [ ] Có ít nhất 1 twist/reveal ở cảnh 6–7; không spoil trong tiêu đề/caption.
- [ ] Kết bằng 2 lựa chọn 2 từ + choice card A đỏ / B teal.
- [ ] Video 60–90 giây, 1080×1920, 30 fps, H.264 + AAC; caption tiếng Việt đủ dấu; âm thanh không clip.
- [ ] Không có chữ/logo lạ, không lộ mặt nhân vật chính, không có artifact tay rõ rệt.
- [ ] Mô tả có **credit voice CC-BY 4.0** + ghi "hư cấu" + khai báo giọng đọc AI (TTS).

---

## 7. Đăng bài (10 phút)

- [ ] **20:00 (giờ Việt Nam)** hằng ngày: đăng TikTok + YouTube Shorts.
- [ ] Tiêu đề = hook; caption = nguyên văn tiêu đề (không spoil); hashtag 4–6 cái (`#POV #MotionComic #TruyenTranh #ChonGi #fyp` + brand + chủ đề — xem `02-prompt-library.md` mục 8).
- [ ] Mô tả dán mẫu có credit: `Giọng đọc: Piper TTS — giọng vi_VN-vais1000-medium (VAIS 1000, CC BY 4.0).`
- [ ] Pinned comment vote: `A hay B? Bình luận để quyết định Phần [N+1] 👇`
- [ ] Trả lời + thả tim các bình luận vote trong 1–2 giờ đầu; ghim comment nổi bật.
- [ ] Compilation (4 tập): nối bằng ffmpeg concat (`studio/README.md` mục *Compilation*), đăng YouTube lúc **12:00** hôm sau (hoặc cuối pod), tiêu đề `POV: [Tên truyện] — Full Story (Cả N Phần)`.
- [ ] Chia sẻ link lên kênh/group phù hợp (không spam).

---

## 8. Ghi KPI (5 phút × 2 lần)

- [ ] Sau **24h**: điền `views_24h`, `comments`, `shares`, `saves`, `followers`, giờ làm, chi phí (`0`).
- [ ] Sau **72h**: điền `views_72h`, `retention_3s_pct` (hoặc viewed vs swiped), `avg_view_pct`, `completion_pct`; tính `comment_rate`, `share_save_rate`, `views_per_hour`.
- [ ] Ghi `notes`: hook nào, lỗi gì (caption/painter/VO), điều cần sửa cho tập sau.
- [ ] Nếu chỉ số xấu: ghi 1 giả thuyết + 1 thay đổi cụ thể cho tập kế tiếp (không sửa quá 2 biến cùng lúc).

---

## Bảng thời gian mục tiêu (chưa tính thời gian render chạy nền)

| Bước | Tập 1–2 | Từ tập 3 | Từ tập 8 |
|---|---|---|---|
| Script JSON | 45' | 30' | 20' |
| Painter / bối cảnh | 2–3h | 45–90' | 30–60' |
| Voice + caption + SFX | 30' | 15–20' | 10–15' |
| Preview + QA | 20' | 10' | 10' |
| Render full + kiểm tra file | 15' (người) | 5–10' (người) | 5–10' (người) |
| Publish + log | 20' | 10–15' | 10' |
| **Tổng** | **≤ 6h** | **≤ 3h** | **≤ 2h** |

---

## Không được làm (don'ts)

- Không thêm bối cảnh/nhân vật mới giữa pod → tốn thời gian + loãng nhận diện. Tối đa 2 painter mới/tập.
- Không viết `<break>` hay SSML trong `text` VO (Piper đọc thành chữ).
- Không quên `git add studio/cache/tts/` khi thêm câu VO mới → CI sẽ lỗi thiếu WAV.
- Không đổi giọng kể, bảng màu, kiểu choice card giữa các tập.
- Không đăng caption dài, không spoil twist, không để câu hỏi vote trong caption.
- Không dùng nhạc trending/không license; không dùng nhân vật bản quyền; không rip asset game; không quên credit voice CC-BY 4.0.
- Không gọi video là "3D" khi hình ảnh là tranh vẽ 2.5D.
- Không bỏ đăng vì video chưa hoàn hảo — **đăng đúng hạn > hoàn hảo**.
- Không mua/đăng ký dùng thử tool trả phí nào trong 30 ngày — ngân sách là **$0**.
