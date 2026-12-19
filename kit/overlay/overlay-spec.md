# OVERLAY SPEC — 1080×1920 (9:16)

Toàn bộ là PNG nền trong suốt, thiết kế cho khung dọc 1080×1920. File đã tạo sẵn trong thư mục này; muốn đổi chữ/số → sửa mục `CONFIG` trong `generate_overlays.py` rồi chạy `python generate_overlays.py` (cần Pillow + font Segoe UI, hoặc thay đường dẫn font khác có dấu tiếng Việt).

> Lưu ý: PNG có chữ/số tĩnh (ví dụ `10:00`, `PIN 12%`). Với số **đếm ngược thay đổi theo thời gian**, hãy tạo text layer động trong CapCut/Resolve theo đúng style bên dưới (dùng HUD PNG làm bản mẫu vị trí/kích thước), và ẩn phần số trong PNG gốc bằng cách tạo biến thể không số hoặc che bằng text layer.

## 1. Danh sách file

| File | Kích thước | Vùng đặt | Thời điểm hiển thị |
|---|---|---|---|
| `choice-card-ab.png` | 1080×1920, trong suốt | y ≈ 1128–1462 | 3 giây cuối (từ giây ~55–58) cho tới hết video |
| `choice-card-example-p1.png` | 1080×1920 | y ≈ 1128–1462 | Bản ví dụ có chữ cho Pod 1 ("QUAY LẠI / BƠI RA"); dùng để tham chiếu hoặc dùng trực tiếp |
| `rule-card.png` | 1080×1920 | y ≈ 330–628 | 3–4 giây khi có tin nhắn/luật từ số lạ |
| `hud-counter.png` | 1080×1920 | x 56, y 300–472 | Suốt cảnh có đồng hồ/pin (có thể giữ cả tập) |
| `caption-sample.png` | 1080×1920 | y ≈ 950–1120 | Tham chiếu style caption; KHÔNG dùng làm caption thật — tạo auto-caption/text layer |
| `generate_overlays.py` | — | — | Script tạo lại toàn bộ PNG |

**Vùng an toàn TikTok/Shorts:** không đặt chữ quan trọng trong 280px trên cùng, 420px dưới cùng và 140px mép phải. Tất cả overlay trên đều nằm trong vùng an toàn.

## 2. Bảng màu & font (khoá theo style bible)

| Thành phần | Màu / giá trị |
|---|---|
| Nền card | `#0B0F14` @ 85% opacity |
| Chữ chính | `#FFFFFF` |
| Chữ phụ | `#CBD5E1` |
| Từ khoá caption | `#FFD400` (vàng) |
| Lựa chọn A | `#FF4D4F` (đỏ) |
| Lựa chọn B | `#2FE6C8` (teal) |
| Rule / cảnh báo | `#FF9F1C` (cam) |
| Font | Segoe UI Bold (`segoeuib.ttf`) + Segoe UI Regular (`segoeui.ttf`) — hỗ trợ tiếng Việt đầy đủ |

## 3. Thông số chi tiết (px, hệ 1080×1920)

### 3.1 Choice card (thẻ chọn A/B)
- **Pill câu hỏi:** canh giữa, y 1128–1200 (cao 72), bo tròn 36, nền tối, viền trắng mờ 2px; chữ 46px Bold trắng: `BẠN CHỌN A HAY B?`
- **Hai box:** y 1222–1462 (cao 240), lề 48 mỗi bên, gap 24 → mỗi box rộng 480, bo góc 30, nền tối, viền 6px màu accent (A đỏ, B teal).
- **Badge A/B:** hình tròn bán kính 34 tại tâm (box.x + 62, box.y + 62), nền màu accent, chữ 44px Bold màu tối `#0B0F14`.
- **Tên lựa chọn:** 58px Bold trắng, canh giữa box tại y = box.y + 128 — **tối đa 2 từ** (QUAY LẠI, BƠI RA, MỞ CỬA, KHÔNG MỞ, GỌI 113...).
- **Mô tả phụ:** 32px Regular `#CBD5E1` tại y = box.y + 190, tối đa 3–4 từ.
- **Hiệu ứng gợi ý:** hiện ở giây 55–58 (kèm 1 tiếng "whoosh" hoặc "hit"), giữ tới hết; có thể thêm scale 90%→100% trong 6 frame.

### 3.2 Rule card (tin nhắn/luật)
- Hộp x 90–990 (rộng 900), mép trên y 330; bo góc 34; nền tối; viền 4px cam.
- Header: chấm tròn cam bán kính 11 tại (x1+51, top+45); chữ 32px Bold cam tại (x1+80, top+45), canh trái: `TIN NHẮN TỪ SỐ LẠ` (đổi được: `LUẬT SỐ 1`, `TIN NHẮN THOẠI`...).
- Nội dung: 58px Bold trắng, canh giữa, dòng đầu tại y = top+120, mỗi dòng cách 74px; tối đa 2–3 dòng, mỗi dòng ≤ 22 ký tự.
- Chiều cao hộp = 96 + (30 + số_dòng × 74) + 24 → 2 dòng = 298px.
- Hiển thị 3–4 giây, có thể kèm hiệu ứng rung nhẹ (2px) hoặc viền nhấp nháy.

### 3.3 HUD counter (đồng hồ/pin/tầng)
- **Pill đồng hồ:** x 56, y 300, 430×92, bo 46, nền tối, viền teal mờ 3px. Icon đồng hồ tròn r=26 tại (x+54, y+46), viền trắng 4px, kim từ (cx, cy−16) tới (cx, cy). Nhãn 22px Bold teal `CÒN LẠI` tại (x+98, y+30); giá trị 40px Bold trắng `10:00` tại (x+98, y+62).
- **Pill pin:** x 56, y 408, 250×64, bo 32, viền trắng mờ 2px; chấm cam r=8 tại (x+36, y+32); chữ 30px Bold trắng `PIN 12%` tại (x+62, y+32).
- Khi làm động: giữ pill tĩnh, tạo text layer cho số; ví dụ đếm ngược `10:00 → 9:50...` mỗi 5–6 giây theo nhịp kể; pin giảm 12% → 11% → 10%.

### 3.4 Caption
- 72px Bold, canh giữa tại x=540, tâm dòng 1 y=1010, dòng 2 y=1100; viền đen 10px; chữ trắng, **1 từ khoá vàng `#FFD400`** mỗi cụm.
- Hiện **2–3 từ/lần**, mỗi cụm ~0,5–0,9 giây (khớp tốc độ VO), không phụ đề dài.
- Trong CapCut: Auto captions → chọn template chữ trắng viền đen → đổi font Bold → tô vàng từ khoá quan trọng → kéo vị trí lên y ≈ 950–1120.

## 4. Cách dùng trong CapCut (desktop/mobile)

1. Tạo project mới tỉ lệ **9:16**, độ phân giải 1080p, 30fps.
2. Import toàn bộ clip + voice + nhạc + SFX.
3. **Overlay → Add overlay** các file PNG (hoặc kéo thả vào track trên cùng của timeline). PNG đã đúng 1080×1920 → scale 100%, không cần chỉnh vị trí.
4. Kéo mép clip để đặt thời lượng: choice card bắt đầu ở giây 55–58 và kéo tới hết timeline; rule card 3–4 giây tại cảnh tương ứng; HUD phủ toàn bộ phần cần hiển thị.
5. Với nội dung cần đổi chữ (choice card theo từng pod, rule card theo từng tập): hoặc sửa `CONFIG` trong `generate_overlays.py` rồi chạy lại để có PNG mới, hoặc tạo Text layer trong CapCut theo thông số mục 3.
6. Đặt caption auto phía trên (ưu tiên track text phía trên overlay card để không bị che).

## 5. Cách dùng trong DaVinci Resolve (free)

- Project Settings → Timeline resolution **1080×1920** (hoặc Custom), 30fps.
- Kéo PNG vào track video phía trên; chỉnh `Inspector → Transform` giữ nguyên scale 100% (hoặc `Zoom` 1.0).
- Thời lượng: kéo clip trên timeline; dùng `Opacity` keyframe cho hiệu ứng hiện/ẩn.
- Chữ động: dùng **Text+** (Fusion) với font Segoe UI Bold, Stroke màu đen ngoài 0.08–0.12, Highlight từ khoá bằng cách tách thành 2 Text+ hoặc dùng Styled Text.

## 6. Quy tắc dùng overlay (bắt buộc)

- Choice card **luôn** ở 3 giây cuối, **luôn** đủ 2 lựa chọn A/B, mỗi lựa chọn ≤ 2 từ, A đỏ — B teal.
- Rule card chỉ dùng cho tin nhắn/luật — không lạm dụng quá 1 lần/tập (trừ khi là luật trung tâm).
- HUD chỉ hiện số có ý nghĩa (đếm ngược, pin, tầng, ngày) — không hiện số trang trí vô nghĩa.
- Không đổi màu/font giữa các tập; muốn đổi → sửa `01-style-bible.md` và `generate_overlays.py` trước.
- Không để overlay che mặt NPC/tay nhân vật ở vùng quan trọng; caption không đè lên choice card.

## 7. Tạo biến thể nhanh

Sửa trong `generate_overlays.py`:

```python
CHOICE_CARDS = [
    {
        "file": "choice-card-p2.png",
        "question": "BẠN CHỌN A HAY B?",
        "a_title": "MỞ CỬA", "a_sub": "Cứu cô ấy?",
        "b_title": "KHÔNG MỞ", "b_sub": "Sợ cái bẫy",
    },
]
RULE_CARD = {"header": "TIN NHẮN TỪ SỐ LẠ", "lines": ["ĐỪNG MỞ CỬA", "SAU 2:47 SÁNG"], "top_y": 330}
HUD = {"top_y": 300, "left_x": 56, "timer_label": "CÒN LẠI", "timer_value": "00:30", "battery": "PIN 8%"}
```

Rồi chạy lại:

```powershell
python generate_overlays.py
```
