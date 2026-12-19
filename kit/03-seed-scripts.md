# SEED SCRIPTS — TẬP 1 CỦA 3 POD

Mỗi script là **bản mẫu hoàn chỉnh cho tập 1** (60–90 giây, 8 cảnh). Tập 2–4 viết tiếp bằng prompt số 2 trong `02-prompt-library.md`, mở đầu bằng kết quả vote của tập trước.
Voice-over đọc chậm, có khoảng lặng; caption chỉ hiện 2–3 từ/lần, từ khoá tô vàng.

> **Track 0Đ ($0, engine `studio/`):**
> - **Pod 1 – Tập 1 đã được hiện thực hoá thành JSON chạy được:** `studio/episodes/pod1_tap1.json` (8 painter trong `studio/povlib/scenes.py`, 71.5 giây, Piper voice + SFX NumPy + rule card + choice card). Dùng file đó làm chuẩn khi viết tập 2–4.
> - Pod 2 và Pod 3 cần thêm 4–6 painter mới mỗi pod (xem `../PLAN-30-NGAY-LOCAL-0D.md` mục 3); phần chữ/tiếng trong script giữ nguyên giá trị.
> - Bỏ các ghi chú kiểu "clip 6–7s, nhiều bản", "character sheet", "nhạc căng dâng": thay bằng `cam`, `sfx` và `painter` trong JSON. Caption/hashtag Track 0Đ: thêm `#MotionComic #TruyenTranh` thay cho `#3Danimation #Truyen3D` (không gọi "3D" khi hình là tranh vẽ 2.5D); nhớ credit voice CC-BY 4.0 trong mô tả.

---

## POD 1 — "LŨ QUÉT MIỀN TRUNG" (sinh tồn bản địa)

**Tiêu đề:** POV: Bạn kẹt trong trận lũ quét miền Trung. Nước dâng 1 mét mỗi 10 phút.
**Logline:** Bạn có 10 phút mỗi mét nước để chọn giữa quay lại tìm mẹ và bơi ra ánh đèn trên đồi.
**Cast:** BẠN (tay hoodie xám); MẸ (áo bà ba sẫm, tóc búi, đứng bên đèn dầu); EM GÁI (chỉ tin nhắn); LOA PHÁT THANH (chỉ giọng).
**Bối cảnh (chỉ 2):** trong nhà cấp 4 (cảnh 1–3, 7–8) và sân sau nhìn lên đồi (cảnh 4–6).
**Tổng VO:** ~165 từ → ~82 giây.

| # | Thời gian | Hình ảnh POV | Camera | VO | Overlay / Caption | SFX |
|---|---|---|---|---|---|---|
| 1 | 0–3s | Nhìn xuống nước đục ngập tới đầu gối trong nhà; tay hoodie xám cầm đèn pin | Look down nhẹ | "Nước đã ngập tới đầu gối. Và cứ mười phút, nó lại dâng thêm một mét." | Caption: **NƯỚC DÂNG 1 MÉT / 10 PHÚT**; HUD `10:00` | Mưa xối xả, nước chảy |
| 2 | 3–13s | Nhìn quanh nhà: bàn ghế trôi, cửa sổ vỡ, bóng đèn vàng nhấp nháy | Look around chậm | "Bạn ở một ngôi nhà cấp bốn ven đồi. Điện mất từ bảy giờ tối. Điện thoại còn mười hai phần trăm pin." | HUD `PIN 12%` | Sấm xa, mưa mái tôn |
| 3 | 13–25s | Nhìn ra cửa: cột loa phát thanh ngoài ngõ, nước cuồn cuộn | Walk chậm tới cửa | "Loa phát thanh ngoài đầu ngõ vang lên: 'Nước sông dâng nhanh, người dân di chuyển lên đồi cao.' Rồi tắt." | Caption: **LOA PHÁT THANH** | Loa rè, tiếng tắt "tụp" |
| 4 | 25–37s | Sân sau: thuyền nhỏ bị nước cuốn lệch, sợi dây căng buộc vào cột | Walk ra sân sau | "Sau nhà, chiếc thuyền nhỏ của bố đã bị nước cuốn lệch. Chỉ còn sợi dây buộc vào cột." | Caption: **THUYỀN CỦA BỐ** | Dây căng kẽo kẹt, nước |
| 5 | 37–49s | Nhìn lên đồi: ánh đèn pin nhấp nháy; con dốc sạt lở | Look up, tilt nhẹ | "Trên đồi, có ánh đèn pin ra hiệu. Nhưng giữa bạn và đồi là con dốc vừa sạt lở." | Caption: **ĐÈN PIN / DỐC SẠT** | Mưa, đất đá lở |
| 6 | 49–61s | Nhìn xuống điện thoại 12%: tin nhắn từ EM GÁI hiện lên | Look down | "Điện thoại rung. Tin nhắn từ em gái: 'Anh ơi, mẹ vẫn ở trong nhà. Mẹ không chịu đi.'" | Rule card tin nhắn: **MẸ KHÔNG CHỊU ĐI** | "Ting" tin nhắn |
| 7 | 61–73s | Quay vào nhà: nước tới ngực; bóng mẹ đứng ở cửa bếp bên đèn dầu | Turn + walk vào | "Bạn quay vào. Nước đã tới ngực. Ở cửa bếp, bóng mẹ vẫn đứng đó, bên ngọn đèn dầu." | Caption: **NƯỚC TỚI NGỰC** | Nước, tim đập |
| 8 | 73–84s | Bàn tay hoodie xám nắm tay nắm cửa, run; freeze frame | Static, handheld nhẹ | "Mười phút nữa, nước sẽ chạm mái. Bạn quay lại tìm mẹ — hay bơi ra chỗ ánh đèn?" | Choice card: **A. QUAY LẠI** (Tìm mẹ) / **B. BƠI RA** (Chỗ ánh đèn) | Nhạc căng dâng, freeze |

**Caption đăng bài (Track 0Đ):** POV: Bạn kẹt trong trận lũ quét miền Trung. Nước dâng 1 mét mỗi 10 phút. #POV #MotionComic #TruyenTranh #ChonGi #LuQuet #fyp
**Pinned comment:** `A (Quay lại tìm mẹ) hay B (Bơi ra ánh đèn)? Bình luận để quyết định Phần 2 👇`
**Ghi chú sản xuất:** **đã dựng sẵn** trong `studio/episodes/pod1_tap1.json` (8 cảnh, 71.5s) — nhà cấp 4 (cảnh 1–3, 6–8) + sân sau/đồi (cảnh 4–5); mưa/nước/đèn nhấp nháy/sét là FX additive; ghi rõ "Tình huống hư cấu" + credit voice CC-BY 4.0 trong mô tả.

---

## POD 2 — "CHUNG CƯ 402" (kinh dị đô thị + rule text)

**Tiêu đề:** POV: Đêm đầu tiên bạn trực bảo vệ chung cư cũ. Số lạ nhắn: "Đừng mở cửa căn 402 sau 2:47 sáng."
**Logline:** Một cô hộ dân nói tầng bốn không có căn 402 — nhưng cánh cửa 402 vừa xuất hiện ngay cạnh phòng bảo vệ.
**Cast:** BẠN (bảo vệ, hoodie xám); CÔ HỘ DÂN (áo ngủ hoa, tóc xoăn ngắn, đèn pin); SỐ LẠ (chỉ tin nhắn).
**Bối cảnh (2):** phòng bảo vệ (cảnh 1–2, 5–8) và hành lang/cầu thang (cảnh 3–4).
**Tổng VO:** ~175 từ → ~84 giây.

| # | Thời gian | Hình ảnh POV | Camera | VO | Overlay / Caption | SFX |
|---|---|---|---|---|---|---|
| 1 | 0–3s | Phòng bảo vệ tối; điện thoại sáng màn hình `02:46`, tin nhắn từ SỐ LẠ | Look down vào điện thoại | "Hai giờ bốn mươi sáu. Số lạ nhắn: 'Đừng mở cửa căn 402 sau hai giờ bốn mươi bảy sáng.'" | Rule card: **ĐỪNG MỞ CỬA CĂN 402 SAU 2:47**; HUD `02:46` | "Ting", tích tắc |
| 2 | 3–13s | Nhìn quanh phòng: 6 màn hình camera, bảng điện nhấp nháy, ca trực đêm đầu tiên | Look around | "Bạn là bảo vệ mới của khu chung cư cũ. Đêm đầu tiên trực ca. Bảng điện tầng một nhấp nháy liên tục." | Caption: **ĐÊM ĐẦU TRỰC CA** | Điện rè, mưa ngoài cửa sổ |
| 3 | 13–25s | Màn hình camera: thang máy dừng tầng 4 (HUD `TẦNG 4`); cửa căn 402 hé mở, không ai bước ra | Push-in chậm vào màn hình | "Hai giờ bốn mươi bảy. Thang máy tự dừng ở tầng bốn. Qua camera, cửa căn 402 hé mở. Không có ai bước ra." | HUD `02:47` | "Ding" thang máy, camera rè |
| 4 | 25–37s | Cầu thang bộ: cô hộ dân áo ngủ hoa, tay cầm đèn pin đi xuống | Walk tới cầu thang | "Cô hộ dân tầng bốn đi thang bộ xuống. Cô nói: 'Tầng bốn làm gì có căn 402 cháu ơi.'" | Caption: **TẦNG 4 LÀM GÌ CÓ CĂN 402** | Bước chân chậm, thở |
| 5 | 37–49s | Quay lại màn hình camera: hành lang tầng một, sát phòng bảo vệ, xuất hiện cánh cửa ghi `402` | Whip-pan nhẹ về màn hình | "Bạn quay lại màn hình. Hành lang tầng một... cạnh phòng bảo vệ... có thêm một cánh cửa. Trên đó ghi: bốn không hai." | Caption: **CĂN 402 Ở TẦNG 1?** | Nhạc trầm dâng, điện rè |
| 6 | 49–61s | Điện thoại rung: tin nhắn thứ hai từ SỐ LẠ | Look down | "Tin nhắn thứ hai hiện lên: 'Tao đã nói rồi. Đừng để nó xuống tầng một.'" | Rule card: **ĐỪNG ĐỂ NÓ XUỐNG TẦNG 1** | "Ting" |
| 7 | 61–73s | Nhìn về cánh cửa phòng bảo vệ đang đóng; ba tiếng gõ; giọng cô hộ dân ngoài cửa | Static, handheld nhẹ | "Ba tiếng gõ cửa. Rồi giọng cô hộ dân: 'Cháu ơi, mở cửa, cứu cô với!'" | Caption: **CÓ NÊN MỞ CỬA?** | 3 tiếng gõ chậm, tim đập |
| 8 | 73–84s | Bàn tay hoodie xám đặt lên tay nắm cửa, khựng lại; freeze frame | Push-in nhẹ vào tay nắm | "Cô ấy vừa nói tầng bốn không có căn 402. Vậy người đang đứng ngoài cửa là ai?" | Choice card: **A. MỞ CỬA** / **B. KHÔNG MỞ** | Nhạc cắt đột ngột, freeze |

**Caption đăng bài:** POV: Đêm đầu tiên bạn trực bảo vệ chung cư cũ. Số lạ nhắn: "Đừng mở cửa căn 402 sau 2:47 sáng." #POV #3Danimation #Truyen3D #ChonGi #KinhDi #fyp
**Pinned comment:** `A (Mở cửa) hay B (Không mở)? Bình luận để quyết định Phần 2 👇`
**Ghi chú sản xuất:** nhân vật cô hộ dân cần character sheet; cảnh camera giám sát có thể làm ảnh riêng (không cần POV) rồi chèn như màn hình; ưu tiên 1 bối cảnh chính.

---

## POD 3 — "CUỘC GỌI TỪ 10 PHÚT SAU" (what-if / thriller thời gian)

**Tiêu đề:** POV: Bạn nhận được cuộc gọi từ chính số của mình. Người gọi nói: "Đừng ra khỏi nhà sau 10 phút nữa."
**Logline:** Chính bạn 10 phút sau gọi về cảnh báo đừng mở cửa — nhưng người ngoài cửa biết chính xác giờ giao hàng của bạn.
**Cast:** BẠN (hoodie xám); BẠN TƯƠNG LAI (chỉ giọng, méo nhẹ); SHIPPER (chỉ giọng ngoài cửa).
**Bối cảnh (2):** căn hộ nhỏ (cảnh 1–2, 6, 8) và cửa chính + mắt mèo (cảnh 3–5, 7).
**Tổng VO:** ~170 từ → ~84 giây.

| # | Thời gian | Hình ảnh POV | Camera | VO | Overlay / Caption | SFX |
|---|---|---|---|---|---|---|
| 1 | 0–3s | Màn hình điện thoại rung: `ĐANG GỌI: BẠN`, đồng hồ `23:50` | Look down | "Mười một giờ năm mươi. Điện thoại reo. Số hiển thị: chính bạn. Giọng trong máy: 'Đừng ra khỏi nhà sau mười phút nữa.'" | HUD `23:50`; rule card: **ĐỪNG RA KHỎI NHÀ SAU 10 PHÚT** | Rung, "ting" |
| 2 | 3–13s | Nhìn quanh căn hộ nhỏ: cửa khoá, rèm kéo kín, không có ai | Look around | "Bạn vừa về sau ca làm. Cửa khoá. Rèm kéo kín. Trong nhà không có ai... ngoài bạn." | Caption: **KHÔNG CÓ AI TRONG NHÀ** | Tủ lạnh ù, đồng hồ tích tắc |
| 3 | 13–25s | Điện thoại: gọi lại → "Thuê bao"; tin nhắn thoại phát giọng chính bạn | Static | "Bạn gọi lại. Thuê bao. Tin nhắn thoại: 'Tao là mày, mười phút sau. Có người đang đứng ngoài cửa.'" | Caption: **TIN NHẮN THOẠI** | "Bíp", giọng méo nhẹ |
| 4 | 25–37s | Nhìn qua mắt mèo (mờ, méo): hành lang trống; đèn cảm ứng bật sáng | Push-in vào mắt mèo | "Bạn nhìn qua mắt mèo. Hành lang trống. Nhưng đèn cảm ứng vừa bật sáng." | Caption: **ĐÈN VỪA BẬT** | "Tách" đèn, nhạc trầm |
| 5 | 37–49s | Nhìn đồng hồ `23:57`; tiếng gõ cửa; giọng shipper ngoài cửa | Look down rồi nhìn lên cửa | "Mười một giờ năm mươi bảy. Có tiếng gõ cửa. 'Anh ơi, shipper đây, đơn của anh trả tiền trước rồi.'" | HUD `23:57` | Gõ cửa, giọng qua cửa |
| 6 | 49–61s | Nhìn xuống bàn: tờ hoá đơn giao hàng, giờ giao `00:07` | Look down | "Bạn không gọi shipper nào. Trên bàn, tờ hoá đơn ghi giờ giao: mười hai giờ bảy phút." | Caption: **GIỜ GIAO: 00:07** | Giấy sột soạt, tích tắc |
| 7 | 61–73s | Điện thoại rung: `BẠN` gọi lại; giọng thì thầm, gấp gáp | Look down | "Điện thoại rung. Chính bạn gọi lại: 'Đừng mở. Đó không phải shipper. Tao đã mở ở lần đầu tiên.'" | Rule card: **ĐỪNG MỞ**; HUD `00:04` | Rung, giọng thì thầm |
| 8 | 73–84s | Tay nắm cửa rung nhẹ theo tiếng gõ mạnh dần; freeze frame | Push-in vào tay nắm | "Mười hai giờ bốn phút. Tiếng gõ mạnh hơn: 'Anh ơi, muộn rồi, mở giúp em.'" | Choice card: **A. MỞ CỬA** / **B. GỌI 113** (Cảnh sát) | Tiếng gõ mạnh, nhạc cắt, freeze |

**Caption đăng bài:** POV: Bạn nhận được cuộc gọi từ chính số của mình. Người gọi nói: "Đừng ra khỏi nhà sau 10 phút nữa." #POV #3Danimation #Truyen3D #ChonGi #WhatIf #fyp
**Pinned comment:** `A (Mở cửa) hay B (Gọi 113)? Bình luận để quyết định Phần 2 👇`
**Ghi chú sản xuất:** không cần NPC có mặt → chỉ cần 2 bối cảnh, dễ sản xuất nhất trong 3 pod; màn hình điện thoại/hoá đơn nên làm graphic riêng trong editor để chữ sắc nét; giữ logic thời gian chặt (23:50 → 23:57 → 00:04 → 00:07).

---

## Cách dùng 3 seed scripts

1. **Day 1–2:** dùng nguyên script P1 (chỉnh câu chữ cho tự nhiên) → sản xuất tập 1.
2. **Tập 2–4 của mỗi pod:** dùng prompt số 2 (`02-prompt-library.md`) với `previous_choice_result` = kết quả vote thật từ bình luận; giữ đúng cast + 2 bối cảnh + 1 twist mới.
3. **Khi đổi pod:** đổi premise/cast nhưng giữ nguyên style bible, overlay kit và cấu trúc 8 cảnh.
