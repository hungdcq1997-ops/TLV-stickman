---
name: TLV-stickman
description: >-
  Làm video dọc hoạt hình người que (stick figure) 2D cho Tang Lễ Việt, hoặc làm lại một video có sẵn (link TikTok, Reels, Shorts)
  theo phong cách người que: chép lời có mốc giây, vẽ cảnh bằng code theo bảng màu TLV, phụ đề tiếng Việt, xuất MP4 1080x1920.
  Dùng khi người dùng gọi "TLV-stickman", "/TLV-stickman", hoặc yêu cầu video người que, stickman, stick figure, giải thích nghi thức,
  phong tục tang lễ bằng hình vẽ. Video hoạt hình 3D có nhân viên dẫn chuyện: dùng mkt-video phần C.
---

# TLV-stickman

Cần có `uv`, `ffmpeg`; thêm `yt-dlp` khi làm lại từ link. `S` = thư mục chứa file này. Không ghi file tập mới, tiếng hay video vào `S`: để trong thư mục việc.

## Các bước

1. **Lấy nguồn.** Có link: `yt-dlp -o src.mp4 <link>`, trích khung (`ffmpeg -i src.mp4 -vf "fps=1/2,scale=270:-1,tile=6x4" -frames:v 1 sheet.jpg`) và xem.
   Chỉ có chủ đề: viết lời đọc 45–60 giây, thu giọng trước, dựng hình sau.
2. **Chép lời:** `uv run --no-project --with faster-whisper --with numpy python $S/nghe.py <tiếng hoặc video>` in mốc giây từng chữ (khoảng 1 phút cho video 48 giây).
   Máy nghe sai từ chuyên ngành (di quan, áo quan, thân xác, tín hiệu, chủ tang): đối chiếu phụ đề trên hình hoặc kịch bản.
3. **Viết tập** `<tập>.py`: chép cấu trúc từ `$S/tap/dap_sieu.py`.
   - Mỗi cảnh là `def s_ten(p, u, t)`: `u` = giây trong cảnh, `t` = giây toàn video. Chỉ vẽ theo `u`, `t`; không dùng `random` thiếu seed.
   - `SCENES = [(bắt đầu, LIGHT | DARK | SPLIT, hàm), …, (tổng số giây, LIGHT, None)]`. Tổng số giây = độ dài tiếng.
   - `CAPS = [(bắt đầu, "cụm chữ"), …]`: 3–8 chữ mỗi cụm, theo nhịp nói. Quá dài thì tự xuống 2 dòng.
   - Mỗi cảnh 1,3–3,5 giây, một ý. Hành động chính (đập, giật mình) rơi đúng chữ tương ứng.
4. **Xem thử:** `uv run --no-project --with skia-python python $S/stickman.py <tập>.py --sheet xem.png [giây …]`, mở ảnh xem từng cảnh.
   Không ghi giây thì lấy 2 khung mỗi cảnh. Động tác nhanh: xem thêm các khung cách nhau 0,1 giây.
5. **Xuất:** `uv run --no-project --with skia-python python $S/stickman.py <tập>.py <tiếng> <ra.mp4>` (dưới 30 giây máy chạy cho video 48 giây).
   Xem lại một dải khung của file đã xuất và kiểm thời lượng bằng `ffprobe`.

## Đồ có sẵn trong `stickman.py`

Khung 1080×1920, mặt đất `G` = 1290, phụ đề ở y = 1492. Giữ hình trong y 430–1330 để tránh giao diện TikTok.

| Nhóm | Hàm |
|---|---|
| Người | `man(p, x, y, s, d, kind, hands, feet, lean, nod, kneel, mouth)`, trả về vị trí 2 tay. `d` = 1 nhìn phải, -1 nhìn trái. `kind`: `staff` áo xanh đậm, `family` áo tang khăn trắng, `monk` áo vàng, `plain`. `mouth`: `flat` `sad` `smile` `closed` `o` |
| Hương linh | `spirit(p, x, y, t, …)`: nét đứt, lơ lửng, có quầng sáng |
| Dáng | `hands` tính từ vai (ra trước, lên trên), sải tay 160. `DOWN`, `PRAY`; đi bộ: `feet=gait(t * 6)`, `hands=swing(t * 6)` |
| Đoàn, đồ lễ | `carried` (đoàn khiêng), `coffin`, `wreath`, `altar`, `curtain`, `lotus`, `petals` |
| Chiếc siêu | `pot(…, crack=0..1)`, `shards`, `smash` (giơ lên rồi đập ở giây `hit`) |
| Hiệu ứng | `burst`, `waves`, `mark` (dấu hỏi), `heart`, `p.glow` |
| Nét tự vẽ | `p.line(điểm, w, c, closed, fill, dash)`, `p.oval(…)`; nét tự rung như vẽ tay |
| Thời gian | `ease(u, a, b)`, `mix`, `mix2`, `clamp` |

Vật mới dùng cho nhiều tập thì thêm vào `stickman.py`; chỉ dùng một lần thì để trong file tập. Sửa `stickman.py` xong phải chạy `--sheet` lại với `tap/dap_sieu.py`.

## Quy tắc thương hiệu

- Màu: Navy `#052037`, Ivory `#F7F5F0`, Slate `#2D4555`, Gold `#D4AF37`; trắng cho áo tang và hoa. Coral `#FF6D29` chỉ cho lời kêu gọi hành động.
- Không vẽ mặt người mất trên ảnh thờ (dùng hoa sen). Nhân viên không cười đùa. Không vẽ cảnh khóc ngất.
- Dùng "áo quan", "an táng", "tro cốt"; tránh "chôn cất", "thiêu xác", "hòm", "xui xẻo", "giá rẻ".
- Trong MKT Planner: đọc thêm `work/db/brand-guideline.md`; file đó đúng hơn khi hai bên khác nhau.

## Trước khi giao

- **Quyền dùng tiếng:** giọng và nhạc của video nguồn không phải của mình. Dùng làm bản nháp thì ghi rõ; bản đăng phải thu lại hoặc được chủ video cho phép.
  Giọng AI chỉ dùng khi CEO đồng ý và giấy phép cho phép thương mại (OmniVoice thì không).
- **Nội dung nghi thức:** lời của video nguồn chưa phải là dữ kiện. Ghi chỗ chưa kiểm chứng và nhờ người làm nghi lễ xác nhận.
- Nộp vào `work/07-nguon-dang-bai/cho-duyet/<ngày>-<tên>/`: video, `kich-ban.md` dạng bảng, file tập. CEO duyệt rồi mới đăng.
