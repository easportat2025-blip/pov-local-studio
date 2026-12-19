# PROMPT LIBRARY — 3D POV STORY (v1.1)

Quy ước: `[CHỮ TRONG NGOẶC]` là biến cần thay. Mọi prompt dùng cho tiếng Việt ở phần VO/caption; prompt ảnh/video viết bằng tiếng Anh.

> **Dùng gì cho Track 0Đ (ngân sách $0, engine `studio/`):** dùng **mục 1 (ý tưởng), 2 (script 8 cảnh), 6 (viết lời cho Piper), 7 (tiêu đề), 8 (caption/hashtag/mô tả), 10 (chuyển script → JSON engine)**.
> **Mục 3, 4, 5 (character sheet, ảnh AI, image-to-video Kling/Veo/Seedance) và ElevenLabs** chỉ là tham khảo cho Track B sau này — Track 0Đ vẽ bối cảnh bằng painter trong `studio/povlib/scenes.py` và đọc voice bằng Piper local.

---

## 1. Prompt sinh ý tưởng mini-series 4 tập

```
You are a short-form POV story showrunner. Create a 4-episode mini-series for
TikTok/Shorts, 60-90 seconds per episode, Vietnamese audience, second person
present tense ("bạn" = the viewer).

Premise: [PREMISE — vd: lũ quét miền Trung / chung cư cũ có luật lạ / cuộc gọi từ 10 phút sau]
Recurring protagonist: "BẠN" — only hands in a charcoal grey hoodie sleeve, black
canvas shoes, worn olive-grey canvas backpack are visible. Never show full face.

Return JSON:
{
  "series_title": "...",
  "protagonist": "...",
  "npc": [{"name": "...", "visual_lock": "..."}],
  "episodes": [
    {
      "n": 1,
      "title": "POV: ... (must contain a specific number/time)",
      "hook_3s": "...",
      "escalation": ["...", "...", "..."],
      "twist_or_reveal": "...",
      "cliffhanger": "...",
      "choice": {"A": "2 từ", "B": "2 từ", "question": "..."},
      "previous_choice_result": null
    }
  ]
}

Rules:
- Episode 1 has no previous_choice_result. Episodes 2-4 MUST open with the result
  of the previous episode's vote ("Bạn đã chọn A..." / "Bạn đã chọn B...").
- Each episode has exactly one binary choice made of two 2-word Vietnamese options.
- Escalate physically (same location, worse position), not by adding new plots.
- Every title contains a concrete number or clock time.
- No copyrighted characters, no real people, no brand names.
- Total voice-over per episode: 170-220 Vietnamese words.
```

---

## 2. Prompt viết script 8 cảnh (dùng cho từng tập)

```
You are a short-form POV story writer. Write episode [N] of the series
"[SERIES_TITLE]" — a 75-second first-person POV story for TikTok/Shorts.

Setting: [2 câu mô tả bối cảnh]
Protagonist: "BẠN" (viewer). Only hands/forearms in grey hoodie sleeves, black
canvas shoes, olive-grey canvas backpack are visible.
NPC: [tên + visual lock]
Previous episode choice result (Ep >= 2): [Bạn đã chọn A/B — hậu quả]
This episode's choice: A = [2 từ] | B = [2 từ]

Rules:
- Second person, present tense, Vietnamese.
- 8 scenes, 6-10 seconds each, one location per scene.
- Hook in the first 3 seconds: a threat or impossible image with a specific number/time.
- 3 complications, each worse than the last. Reveal the "why" only in scene 6-7.
- No exposition before scene 3.
- End on cliffhanger + binary choice. No resolution.
- Voice-over max 22-26 Vietnamese words per scene.

Output JSON:
[{"scene":1,"time":"0-3s","visual":"...","camera":"...","vo":"...",
  "caption":"...","overlay":"none|hud|rule|choice","sfx":"..."}]
```

**Kiểm tra script trước khi sản xuất:**
- [ ] Hook 3 giây đầu có số/mốc thời gian? Có hình ảnh vô lý hoặc mối đe doạ?
- [ ] Tập ≥ 2 có mở bằng kết quả vote tập trước?
- [ ] Đúng 8 cảnh, 1 bối cảnh/cảnh, tổng VO 170–220 từ?
- [ ] Twist ở cảnh 6–7, không giải thích sớm?
- [ ] 2 lựa chọn đối xứng, mỗi cái 2 từ, dễ gõ comment?
- [ ] Tổng thời lượng dự kiến 60–90 giây?
- [ ] Không có tên thương hiệu, nhân vật bản quyền, người thật?

---

## 3. Character sheet "BẠN" + NPC

**BẠN (dùng 1 lần, lưu làm reference cho mọi pod):**

```
Character sheet, 3 views (front / side / back) on neutral grey background,
3D render, semi-realistic stylized character:
a Vietnamese man in his early 20s, lean build, wearing a charcoal grey hoodie,
black jogger pants, black canvas sneakers, a worn olive-grey canvas backpack,
tan skin, short black hair (only visible from behind),
holding a black smartphone in his right hand.
No face front view needed for POV, but keep consistent body proportions.
Clean studio lighting, no text, no watermark.
```

**NPC mẫu (P2 — Cô hộ dân):**

```
Character sheet, front and side view, neutral grey background, 3D render,
semi-realistic stylized: a Vietnamese woman in her late 50s, short curly black
hair, wearing faded floral pajamas, holding a small flashlight, tired eyes,
slightly hunched posture. Clean studio lighting, no text, no watermark.
```

---

## 4. Prompt ảnh scene POV (9:16)

```
[STYLE BLOCK — giữ nguyên mọi cảnh]:
hyperreal 3D render, cinematic, slightly desaturated, teal shadows and amber
practical lights, film grain, 9:16 vertical

[POV BLOCK — giữ nguyên mọi cảnh]:
first-person POV through the eyes of the wearer, strong barrel distortion,
the picture fills the entire vertical frame, no black circle, camera at eye
level 1.6m, the character's own hand in a charcoal grey hoodie sleeve visible
at the bottom of the frame

[SCENE]:
[SCENE + ACTION + VIETNAMESE DETAILS], [LIGHT], [WEATHER]
vertical 9:16, 1080x1920, no text, no watermark, no subtitles, no black vignette
```

**Negative prompt:**
```
third-person view, drone shot, orbit camera, over-the-shoulder, black vignette,
round fisheye border, text, watermark, subtitles, logo, brand logos, extra
fingers, merged hands, deformed hands, modern wristwatch, printed signage
```

**Ví dụ hoàn chỉnh (P1 — cảnh 1):**
```
hyperreal 3D render, cinematic, slightly desaturated, teal shadows and amber
practical lights, film grain, 9:16 vertical; first-person POV through the eyes
of the wearer, strong barrel distortion, the picture fills the entire vertical
frame, no black circle, camera at eye level 1.6m, the character's own hand in
a charcoal grey hoodie sleeve holding a dim flashlight visible at the bottom
of the frame; muddy floodwater rising to knee level inside an old Vietnamese
single-story house, floating wooden furniture, rain pouring through a broken
window, single warm bulb flickering; vertical 9:16, 1080x1920, no text, no
watermark, no subtitles, no black vignette
```

---

## 5. Prompt image-to-video POV (Kling 4.0 / Seedance 2.5 / Veo 3.1)

Nguyên tắc: **ảnh POV trước → image-to-video**; mỗi clip **1 chuyển động**; 6–8 giây; generate 2–4 bản chọn bản sạch.

```
[MOTION — chọn đúng 1]:
- "slow walk forward through [LOCATION], camera bobs naturally with each footstep,
  the hand in a grey hoodie sleeve sways at the bottom of the frame"
- "slowly look left then right from eye level, hand stays at the bottom of frame,
  handheld POV drift"
- "the hand reaches forward to [ACTION], slight handheld sway, POV stays at eye level"
- "pull back slightly while keeping first-person POV, handheld bob, hand in frame"

[ATMOSPHERE]: rain streaks, flickering warm bulb, dust particles, wet reflections
[CONSTRAINT]: single continuous first-person POV shot, no camera orbit, no
third-person view, no reveal of the protagonist's face, photorealistic motion
```

**Retry protocol:** nếu tay biến dạng → đổi tay sang tư thế tĩnh (cầm đèn, đặt lên lan can, nắm cửa), che thêm tay áo/găng; nếu camera mất POV → giảm độ phức tạp chuyển động, thêm "hand visible at bottom of frame"; nếu vật thể tan chảy → cắt cảnh ngắn hơn 5–6s hoặc bỏ chi tiết mảnh khỏi khung.

---

## 6. Voice script (Piper local — Track 0Đ; ElevenLabs chỉ còn là tham khảo)

**Track 0Đ — quy tắc viết lời cho Piper (`vi_VN-vais1000-medium`):**
- Mỗi phần tử `vo` trong JSON là **một câu**; engine tự chèn khoảng lặng `vo_gap` (0.34s) giữa các câu và `pad_tail` (0.60s) cuối cảnh. **Không viết thẻ `<break>`** — Piper sẽ đọc thành chữ.
- Câu ngắn 8–18 từ, đủ dấu câu; dùng dấu ba chấm `...` để ngắt nhịp, gạch ngang `—` để nhấn. Tránh viết tắt/số khó đọc (viết "mười hai phần trăm" thay vì "12%"; "hai giờ bốn mươi bảy" thay vì "2:47" nếu giọng đọc sai).
- Tốc độ chậm đạt bằng cấu hình `voice` trong JSON (`length_scale` 2.10, `noise_scale` 0.55, `noise_w_scale` 0.38, `sentence_silence` 0.25) — không cần ghi chú tốc độ trong text.
- Caption tách riêng bằng `cap` (mảng chuỗi cho từng câu VO, tối đa 2 dòng, 2–3 từ/dòng), từ khoá bọc `*...*` để tô vàng `#FFD400`; xuống dòng bằng `\n`.
- Giữ **1 giọng cố định** cho cả kênh. Nghe lại `studio/build/<id>_audio.wav` trước khi render full; từ nào đọc sai → viết phiên âm hoặc đổi từ đồng nghĩa.

**Mẫu (đúng kiểu JSON engine, xem `studio/episodes/pod1_tap1.json`):**
```json
"vo": [
  {"text": "Nước đã ngập tới đầu gối.", "cap": ["NƯỚC ĐÃ NGẬP", "TỚI *ĐẦU GỐI*"]},
  {"text": "Và cứ mười phút, nó lại dâng thêm một mét.", "cap": ["CỨ *MƯỜI PHÚT*", "DÂNG THÊM *MỘT MÉT*"]}
]
```

**Tham khảo Track A (ElevenLabs — không dùng trong Track 0Đ):** viết từng câu, chèn `<break time="0.8s"/>`, giọng nam/nữ 25–35 trầm, chọn 1 voice cố định (Voice Design).

---

## 7. Ngân hàng tiêu đề / hook (12 công thức)

| Công thức | Ví dụ |
|---|---|
| POV + tình huống + con số đếm ngược | "POV: Bạn kẹt trong trận lũ quét miền Trung. Nước dâng 1 mét mỗi 10 phút." |
| POV + số lạ + luật | "POV: Số lạ nhắn: 'Đừng mở cửa căn 402 sau 2:47 sáng'." |
| POV + cuộc gọi từ tương lai | "POV: Bạn nhận được cuộc gọi từ chính mình 10 phút sau." |
| POV + địa điểm + giờ | "POV: 2 giờ sáng, bạn là bảo vệ duy nhất ở chung cư cũ." |
| POV + nghề + tình huống | "POV: Bạn là shipper cuối cùng còn ngoài đường lúc 3 giờ sáng." |
| POV + "lần đầu tiên" | "POV: Lần đầu tiên bạn nghe thấy tiếng gõ cửa từ căn hộ bỏ trống." |
| POV + "người ta nói" | "POV: Người ta nói tầng 13 không có thật. Nhưng thang máy vừa dừng ở đó." |
| POV + 2 lựa chọn | "POV: Bạn có 30 giây để chọn: mở cửa hay nhảy qua cửa sổ." |
| POV + "đừng" | "POV: Đừng quay đầu lại khi nghe thấy tiếng gọi tên mình." |
| POV + tin nhắn cuối | "POV: Tin nhắn cuối cùng mẹ gửi: 'Con đừng về nhà tối nay'." |
| POV + điều bất thường lặp lại | "POV: Cứ 10 phút, điện thoại bạn lại reo từ số của chính mình." |
| POV + mục tiêu rõ ràng | "POV: Bạn có 40 phút để ra khỏi tòa nhà trước khi nước chạm mái." |

**Quy tắc:** tiêu đề phải có **POV:** + **một con số/mốc thời gian** + **không spoil twist**.

---

## 8. Caption, hashtag, pinned comment

- **Caption đăng bài:** nguyên văn tiêu đề + hashtag.
- **Hashtag — Track 0Đ (không gọi "3D" khi hình là tranh vẽ 2.5D):** `#POV #MotionComic #TruyenTranh #ChonGi #fyp` + brand hashtag + 1 hashtag chủ đề. (Bản Track A dùng `#3Danimation #Truyen3D` — chỉ dùng khi thật sự có hình 3D.)
- **Pinned comment (tập 1–3):** `A hay B? Bình luận để quyết định Phần [N+1] 👇`
- **Pinned comment (tập cuối pod):** `Bạn đoán đúng chưa? Bình luận lý thuyết của bạn 👇` + gợi ý pod tiếp theo.
- **Mô tả mẫu — Track 0Đ (có credit voice CC-BY 4.0 bắt buộc):**
  ```
  POV: [TÊN TRUYỆN] — Phần [N] | Truyện tranh động POV
  Bạn là nhân vật chính. Bạn quyết định kết cục.
  Tình huống hư cấu. Hình ảnh vẽ bằng code; giọng đọc tổng hợp bằng AI (TTS).
  Giọng đọc: Piper TTS — giọng vi_VN-vais1000-medium (VAIS 1000, CC BY 4.0).
  Âm thanh: tổng hợp bằng NumPy. Font: Be Vietnam Pro (SIL OFL 1.1).
  #POV #MotionComic #TruyenTranh #ChonGi #[ChuDe]
  ```
- **YouTube description mẫu (compilation):**
  ```
  POV: [TÊN TRUYỆN] — Full Story (Cả 4 Phần) | Truyện tranh động POV
  Bạn là nhân vật chính. Bạn quyết định kết cục.
  Tình huống hư cấu. Hình ảnh vẽ bằng code; giọng đọc tổng hợp bằng AI (TTS).
  Giọng đọc: Piper TTS — giọng vi_VN-vais1000-medium (VAIS 1000, CC BY 4.0).
  #POV #MotionComic #TruyenTranh
  ```

---

## 9. Chuỗi prompt từng bước cho 1 tập mới (tóm tắt)

**Track 0Đ (đang dùng):**
1. Prompt mục 1 (nếu cần ý tưởng) → chốt outline 4 tập.
2. Prompt mục 2 → script 8 cảnh → kiểm tra checklist → chốt nội dung.
3. Prompt mục 10 → chuyển thành JSON engine (`studio/episodes/podN_tapM.json`).
4. Chọn painter tái dùng + tối đa 2 painter mới (`studio/povlib/scenes.py`); chỉnh `cam`/`sfx`/`rule`.
5. `python studio/render.py episodes/podN_tapM.json --no-render` → nghe `studio/build/podN_tapM_audio.wav` → sửa lời/caption.
6. `--preview` (540×960) → duyệt 8 cảnh + choice card → sửa → render full (nền) hoặc push GitHub Actions.
7. Đăng 20:00 kèm mô tả + credit voice → log KPI (`04-episode-sop.md`).

**Track A cũ (tham khảo, cần ngân sách):** prompt mục 3 → character sheet; mục 4 → 8–10 ảnh POV; mục 5 → image-to-video 6–8s/clip (2–4 bản/clip); mục 6 → ElevenLabs từng câu; edit CapCut/Resolve + overlay.

---

## 10. Prompt chuyển script 8 cảnh → JSON engine (Track 0Đ)

Dùng sau khi đã chốt script ở mục 2. Dán script + chọn sẵn tên painter/ID.

```
You convert a finalized 8-scene Vietnamese POV script into the JSON spec for my
local 2.5D renderer. Output ONLY valid JSON (UTF-8, no markdown, no comments).

Top-level fields:
- "id": "[pod1_tap2]"
- "title": "[full Vietnamese episode title, ends with — Phần N]"
- "fps": 30
- "voice": {"engine": "piper", "model": "voices/vi_VN-vais1000-medium.onnx",
            "length_scale": 2.10, "noise_scale": 0.55, "noise_w_scale": 0.38,
            "sentence_silence": 0.25, "gain": 0.98}
- "vo_gap": 0.34, "pad_lead": 0.28, "pad_tail": 0.60
- "hud": {"label": "[CÒN LẠI]", "timer_start": [600], "battery": [12]}   // omit if episode has no timer
- "choice": {"question": "BẠN CHỌN A HAY B?", "a": ["[2 từ]", "[mô tả ngắn]"],
              "b": ["[2 từ]", "[mô tả ngắn]"], "show": 4.8}
- "scenes": [ exactly 8 scene objects ]

Each scene object:
- "id": "s1_[slug]" ... "s8_[slug]"
- "painter": one of [PAINTER_NAMES — e.g. flood_look_down, flood_look_around, flood_door_alley,
  flood_backyard_boat, flood_hill_light, flood_phone, flood_kitchen_mother, flood_door_knob]
- "params": {}   // or painter params if known
- "cam": {"zoom": [1.04, 1.10], "pan": [0, 0], "tilt": [0, 0], "shake": 2.5, "bob": 0.6}
- "min_duration": [6.5]
- "vo": [ {"text": "[one Vietnamese sentence, speakable by TTS, no <break> tags]",
           "cap": ["[UP TO 3 WORDS] *[KEYWORD]*", "[SECOND LINE]"]}, ... ]
- "rule": {"header": "[TIN NHẮN • ...]", "lines": ["[RULE TEXT]"], "at": [7.1], "dur": [3.0]}
- "sfx": [ {"type": "rain", "gain": 0.14}, {"type": "thunder", "gain": 0.3, "at": 3.6} ]

Rules:
- Scene 8 has the twist/cliffhanger and leads into the A/B choice; do not resolve it.
- 2-3 VO sentences per scene, max 18 words each; total 15-22 sentences per episode (60-90s).
- Every "vo" item has 1-2 caption chunks; each chunk max 2 short lines (≤ 14 chars/line),
  UPPERCASE with Vietnamese diacritics, exactly ONE *keyword* per chunk.
- SFX types allowed: rain, water, drone, heartbeat, tick, thunder, knock, ding, splash, whoosh.
- Episodes 2+ open with the result of the previous vote in scene 1.
- Keep every number from the script (countdown, clock, percentage).
```
