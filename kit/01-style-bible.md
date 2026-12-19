# STYLE BIBLE — KÊNH 3D POV STORY (v1.1, 19/12/2026)

Tài liệu này là "hiến pháp" hình ảnh + âm thanh của kênh. Mọi tập phải tuân theo; muốn đổi thì đổi ở đây trước, rồi mới áp dụng.

> **Cập nhật Track 0Đ (ngân sách $0):** hình ảnh sản xuất local bằng engine `studio/` theo phong cách **2.5D POV vector noir (motion comic)** — xem mục 3.1. Các mục 3 (style 3D hyperreal), prompt ảnh/video AI và ElevenLabs chỉ còn áp dụng nếu sau này chuyển sang Track B (có máy khoẻ/ngân sách). **Không gọi video là "3D" nếu hình ảnh là tranh vẽ 2.5D** — dùng "POV story / motion comic".

---

## 1. Định vị

- **Tên kênh (chọn 1, kiểm tra handle còn trống):** `Góc Nhìn Của Bạn` · `POV Việt` · `Bạn Chọn Gì?` · `Chuyện Của Bạn 3D` · `First Person VN`
- **Tagline:** *"Bạn là nhân vật chính. Bạn quyết định kết cục."*
- **Khán giả:** 16–34 tuổi, Việt Nam (mở rộng Đông Nam Á nếu có phụ đề), xem TikTok/Shorts buổi tối; thích giật gân, sinh tồn, kinh dị đô thị, what-if.
- **Định dạng:** mini-series POV 3D, mỗi tập 60–90 giây, 4 tập/pod, vote A/B bằng bình luận; bản gộp `Full Story (Cả N Phần)` 4–10 phút trên YouTube.
- **Ngôn ngữ:** tiếng Việt, kể ngôi thứ hai **"bạn"**, thì hiện tại. Giọng kể trầm, chậm, thì thầm; tốc độ ~2,5–2,8 từ/giây.
- **Không phải:** kênh tin tức, kênh kể lại phim, hay "AI slop" template. Mỗi tập có tình huống gốc + lựa chọn có hậu quả.

---

## 2. Nhân vật "BẠN" (nhận diện xuyên suốt mọi pod)

Người xem không thấy mặt "BẠN" — chỉ thấy **tay, tay áo, giày, ba lô, bóng đổ, phản chiếu**. Giữ các chi tiết này giống nhau ở mọi tập và mọi pod:

| Bộ phận | Mô tả khoá (dùng trong mọi prompt) |
|---|---|
| Tay | Tay nam 20–30 tuổi, da hơi rám, **ống tay áo hoodie xám** phủ tới mu bàn tay |
| Trang phục | Hoodie xám than (`charcoal grey hoodie`), quần jogger đen, **giày vải đen** |
| Phụ kiện | **Ba lô vải cũ màu xám rêu** (`worn olive-grey canvas backpack`), dây đeo chéo |
| Điện thoại | Điện thoại đen ốp trong, màn hình khoá hiển thị **02:47** (chi tiết thương hiệu lặp lại) |
| Bóng/phản chiếu | Khi cần lộ mặt: chỉ qua gương bẩn / màn hình tắt / vũng nước — không bao giờ quay mặt trực tiếp |

**NPC:** mỗi pod chỉ 1–2 NPC, tạo character sheet riêng, giữ nhất quán trong 4 tập. Ví dụ: P1 có "MẸ" (áo bà ba sẫm, tóc búi, đứng ở cửa bếp); P2 có "CÔ HỘ DÂN" (áo ngủ hoa, tóc xoăn ngắn, tay cầm đèn pin); P3 chỉ có giọng nói (BẠN tương lai, shipper), không cần mặt.

**Quy tắc cast:** không dùng khuôn mặt/giọng người thật; không dùng nhân vật có bản quyền (Roblox, Minecraft, hoạt hình nổi tiếng); tên nhân vật là tên gốc, phổ thông (Raka, Dimas... là cast của kênh khác — không copy).

---

## 3. Phong cách hình ảnh

- **Style chính:** `hyperreal 3D render`, ánh sáng điện ảnh, hơi trầm, **giảm bão hoà nhẹ**, tông **teal (bóng tối) + amber (đèn vàng/nến/đèn đường)**.
- **Chất liệu Việt Nam:** tường vôi ố vàng, nền gạch bông cũ, cửa sắt gỉ, dây điện lòng thòng, mưa rơi trên mái tôn, đèn huỳnh quang nhấp nháy, biển số nhựa, quạt trần cũ.
- **Khung hình:** dọc **9:16, 1080×1920**, 24–30 fps. Không viền đen; không chữ do model sinh ra.
- **Vùng an toàn (safe zone):** tránh chi tiết quan trọng ở **280px trên cùng** (thanh trạng thái) và **420px dưới cùng** + **140px mép phải** (UI TikTok). Choice card đặt trong khoảng y = 1200–1480; rule card đặt y = 150–420.
- **Bảng màu overlay (khoá):**

| Thành phần | Màu |
|---|---|
| Nền card | `#0B0F14` độ mờ 82% |
| Chữ chính | `#FFFFFF` |
| Từ khoá / nhấn | Vàng `#FFD400` |
| Lựa chọn A (đỏ) | `#FF4D4F` |
| Lựa chọn B (teal) | `#2FE6C8` |
| Cảnh báo / rule | `#FF9F1C` |

- **Font:** `Segoe UI` Bold/Black (bản Track A) — **Track 0Đ dùng `Be Vietnam Pro`** (Bold/ExtraBold/Regular, OFL, trong `studio/fonts/`) vì hỗ trợ tiếng Việt đầy đủ và có sẵn trên mọi máy/CI.
- **Độ dài cảnh:** 6–10 giây/cảnh, 8–10 cảnh/tập. Cắt cảnh trước khi khung hình lỗi.

### 3.1 Track 0Đ — phong cách vector noir local (bắt buộc khi dùng `studio/`)

- **Chất liệu:** tranh vector nhiều lớp (Pillow, supersample 2×) — bóng tối teal `#0B1620`–`#16303A`, đèn vàng/cam amber `#FFB454`–`#FFD27A`, mưa/nước là các lớp additive riêng; viền tối (vignette) nhẹ.
- **Chiều sâu:** mỗi cảnh có tiền cảnh (tay POV / khung cửa / cột), trung cảnh (hành động), hậu cảnh (trời, đồi, hành lang) + lớp sáng (đèn, tia, phản chiếu). Camera affine pan/zoom/tilt + rung tay + nhấp nháy đèn + mưa/nước cuộn thay cho video AI.
- **Tay POV:** dùng chung `draw_flashlight_hand`, `draw_phone_hand`, `draw_doorknob_hand` trong `studio/povlib/art.py` (da rám, hoodie xám than) — giữ nhận diện "BẠN" ở mọi pod.
- **Khung hình:** 1080×1920, 30 fps; ảnh nền vẽ ở 1.18× + lề overscan 150px mỗi phía để camera không lộ mép.
- **Overlay engine tự vẽ:** caption canh giữa `y ≈ 1008` (chữ trắng đậm, từ khoá vàng `#FFD400`, tự xuống dòng theo câu); HUD góc trái trên (`x=56, y=300`); rule card `top_y ≈ 310`; choice card ở đáy khung (hiện từ `total - choice.show` tới hết, camera đứng yên + FX đóng băng ở cảnh cuối). Không dùng overlay tĩnh khi đã dùng engine.
- **Độ dài:** 60–90 giây; 8 cảnh; không cảnh nào ngắn hơn ~5 giây (để VO đọc kịp và mắt kịp đọc caption).

---

## 4. Quy tắc camera POV (bắt buộc trong mọi prompt ảnh + video)

1. **"first-person POV through the eyes of the wearer"** — mở đầu prompt bằng câu này.
2. **Barrel distortion** — mô tả `"strong barrel distortion, the picture fills the entire vertical frame, no black circle"`; **không** viết "fisheye lens".
3. **Bàn tay trong khung** — `"the character's own hand in a charcoal grey hoodie sleeve visible at the bottom of the frame"`.
4. **Eye-level** — `"camera at eye level, 1.6m height"`.
5. **Head-bob** — `"camera bobs and sways naturally with each footstep"` (khi đi).
6. **Một chuyển động/clip** — đi tới, HOẶC nhìn quanh, HOẶC với tay; không kết hợp nhiều chuyển động.
7. **Foreground frame** — khung cửa, tay nắm cửa, mép bàn, dây phơi, lan can ở rìa khung để tạo chiều sâu.
8. **Face reveal qua gương** — `"seen only in a dirty mirror, reflection only"` nếu buộc phải lộ mặt.

**Negative prompt chung:**
`third-person view, drone shot, orbit camera, over-the-shoulder, black vignette, round fisheye border, text, watermark, subtitles, logo, extra fingers, merged hands, deformed hands, modern brand logos, cartoon face of viewer`

---

## 5. Overlay kit (4 thành phần — file PNG trong `overlay/`)

| Thành phần | File | Vị trí | Khi nào dùng |
|---|---|---|---|
| Choice card A/B | `choice-card-ab.png` | y ≈ 1200–1480 | 3 giây cuối mỗi tập (từ cuối cảnh 7) |
| Rule card | `rule-card.png` | y ≈ 150–420 | Khi có tin nhắn/luật từ số lạ (P2, P3) |
| HUD counter | `hud-counter.png` | góc trên trái, y ≈ 90–200 | Đồng hồ đếm ngược, pin, số tầng, ngày |
| Caption style mẫu | `caption-sample.png` | y ≈ 900–1050 | Tham chiếu khi tạo auto-caption |

- **Caption:** hiện **2–3 từ/lần**, canh giữa, chữ trắng đậm viền đen; **một từ khoá màu vàng `#FFD400`** mỗi cụm. Không phụ đề dài.
- **Choice card:** câu hỏi ngắn phía trên (`BẠN CHỌN A HAY B?`), 2 box cạnh nhau: **A = đỏ**, **B = teal**, mỗi box 1 từ khoá 2 từ + 1 dòng phụ ngắn. Hiệu ứng: hiện ở giây 55–58, giữ tới hết video.
- **Rule card:** tiêu đề `TIN NHẮN TỪ SỐ LẠ` màu cam + nội dung luật in đậm; hiện 3–4 giây rồi tắt (hoặc giữ nếu là luật trung tâm).
- **HUD:** pill tối giản hiển thị con số đếm ngược (`10:00`, `PIN 12%`, `TẦNG 13`) — cập nhật ở editor bằng keyframe/text.

---

## 6. Âm thanh

- **VO:** thì thầm, trầm, chậm; thu/generate từng câu, có khoảng lặng 0,5–2,5s trước twist.
  - **Track 0Đ:** Piper TTS local, giọng `vi_VN-vais1000-medium` (1 giọng cố định cho cả kênh), đọc chậm bằng `length_scale` 2.1 + `vo_gap` 0.34s + `pad_tail` 0.60s (cấu hình trong JSON tập; đo được 71.5s cho 20 câu của `pod1_tap1`). **Bắt buộc ghi credit CC-BY 4.0** trong mô tả video (mẫu ở `studio/README.md`).
- **Nhạc nền:** drone trầm 55–70 BPM hoặc piano tối giản; **original sound / nhạc có license** (YouTube Audio Library, tự tạo) — không dùng trending sound để tránh bị xét "unoriginal".
  - **Track 0Đ:** không cần file nhạc — engine tự sinh lớp `drone` (NumPy) trầm 55 Hz; ambience `rain` / `water`; không dùng nhạc trending.
- **SFX thương hiệu (dùng lặp lại):** 3 tiếng gõ cửa chậm; tiếng "ting" tin nhắn; tiếng tích tắc đồng hồ; tiếng nước dâng; tiếng thở gần mic; tiếng thang máy "ding".
  - **Track 0Đ:** tất cả SFX được tổng hợp NumPy (`studio/povlib/audio.py`): `rain, water, drone, heartbeat, tick, thunder, knock, ding, splash, whoosh` — khai báo trong `sfx` của từng cảnh.
- **Mix:** 1 lớp ambience + 1 lớp nhạc + tiếng động điểm. VO luôn rõ hơn nhạc 6–10 dB. Không chồng quá 3 lớp. Master chống clip mềm ở 0.95; đo trên `pod1_tap1`: peak 0.95, RMS toàn bài −17.0 dBFS, VO −14 đến −18 dBFS, khoảng lặng giữa câu −24 đến −30 dBFS.

---

## 7. Ngôn ngữ tiêu đề, caption, hashtag

- **Tiêu đề = hook:** `POV: [tình huống] + [con số/mốc thời gian]`. Ví dụ: *"POV: Bạn kẹt trong trận lũ quét miền Trung. Nước dâng 1 mét mỗi 10 phút."*
- **Caption đăng bài = nguyên văn tiêu đề** (không spoil twist, không để câu hỏi vote trong caption — dồn vote vào pinned comment).
- **Hashtag cố định (4–6):** `#POV #3Danimation #Truyen3D #ChonGi #fyp` + brand hashtag riêng (vd `#GocNhinCuaBan`) + 1 hashtag chủ đề (`#LuQuet`, `#KinhDi`).
- **Pinned comment:** `A hay B? Bình luận để quyết định Phần 2 👇` (đổi số phần cho phù hợp).
- **Chuỗi tên series:** `POV: [Tên truyện] — Phần N`; bản gộp: `POV: [Tên truyện] — Full Story (Cả N Phần)`.

---

## 8. Guardrail nội dung & pháp lý

- Ghi rõ **"Tình huống hư cấu"** trong mô tả/video nếu dùng bối cảnh thiên tai, bệnh dịch, tội phạm — tránh gây hiểu nhầm là tin thật.
- Không mô tả bạo lực máu me cực đoan, không nhắm vào trẻ em, không nội dung gây hoảng loạn thật.
- **Khai báo nội dung AI** theo chính sách TikTok/YouTube (nhãn altered/synthetic content khi cần).
- **License (Track 0Đ — tất cả $0):** hình ảnh do engine tự vẽ; SFX tổng hợp NumPy; font `Be Vietnam Pro` (SIL OFL 1.1 — giữ `studio/fonts/OFL.txt`); voice Piper `vi_VN-vais1000-medium` (**CC-BY 4.0 — bắt buộc attribution**, giữ `studio/voices/MODEL_CARD.txt`). Nếu dùng thêm asset ngoài: chỉ asset có license thương mại; nhạc có license; không voice-clone giọng người thật khi chưa được phép.
  - Credit voice mẫu (dán vào mô tả mọi video): `Giọng đọc: Piper TTS — giọng vi_VN-vais1000-medium (VAIS 1000, CC BY 4.0).`
- **Khai báo AI:** nội dung có giọng đọc tổng hợp bằng AI (TTS) → cân nhắc gắn nhãn "altered/synthetic content" theo chính sách nền tảng; hình ảnh là tranh vẽ bằng code, không phải người thật.
- **Không** dùng nhân vật thương hiệu, không rip asset game, không dùng khuôn mặt/giọng người thật khi chưa được phép.
- Lưu **license/credit** theo từng pod trong `assets/_licenses/` (hoặc ghi rõ trong mô tả video).

---

## 9. Bản sắc thương hiệu (nhắc lại trong mọi tập)

1. Người xem luôn là **"BẠN"** — tay hoodie xám, giày vải đen, ba lô xám rêu.
2. Luôn có **một con số đếm ngược** hoặc mốc thời gian cụ thể.
3. Luôn kết bằng **2 lựa chọn 2 từ** + card A/B đỏ/teal.
4. Luôn có **một chi tiết Việt Nam** rõ ràng (loa phát thanh, mưa mái tôn, chung cư cũ, shipper đêm...).
5. **Không spoil twist** trong tiêu đề/caption.
