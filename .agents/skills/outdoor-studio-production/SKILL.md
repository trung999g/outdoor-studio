---
name: outdoor-studio-production
description: Chạy dây chuyền tự động của Outdoor Studio (tìm ngách, viết truyện dài, cho Codex vẽ nhân vật, bối cảnh, cảnh và khung video, kiểm duyệt từng ảnh, xuất bài chờ duyệt) hoặc viết, sửa một truyện trong stories/. Dùng cho lần chạy theo lịch và khi chủ kênh nhờ làm truyện mới.
---

# Kế hoạch kênh (bắt buộc)
Đầu mỗi lượt chạy gọi `python -m studio ke-hoach` và làm đúng `rules` của giai đoạn hiện tại; chỉ viết truyện ở `allowed_niches`. Không tự đổi kế hoạch; muốn đổi thì báo chủ kênh. Cuối lượt ghi số người theo dõi đọc được bằng `python -m studio theo-doi tiktok|youtube <số>`. Mục `decisions` của `ke-hoach` là việc chủ kênh đã hẹn quyết định sau: trước ngày đó giữ nguyên (không đổi độ dài Short), tới ngày đó chỉ báo chủ kênh kèm số liệu để họ quyết. Chi tiết: docs/KE-HOACH-KENH.md.

# Làm việc liên tục (chủ kênh quy định ngày 16/12/2026)
Studio không được nằm chờ. Xong việc này thì nối ngay việc kế tiếp, không đợi lần chạy hằng giờ sau. Khi `next` trả `cho` (Codex đang vẽ) thì chờ ở nền, cứ vài phút gọi lại `next`, và soát hay dựng ngay khi có việc. Chỉ dừng khi `next` trả `dung` do các điểm dừng đã đặt (đủ bài chờ duyệt, quá nhiều bài hẹn sẵn, 80% gói tuần), hoặc khi cần chủ kênh cấp quyền hay duyệt. Không còn giới hạn số ảnh mỗi ngày (`limits.images_per_day` là null).

# Vòng chạy

Claude viết và kiểm duyệt. Codex vẽ. Hai bên chạy song song: Codex vẽ ở nền trong lúc Claude soát ảnh đã xong.

Lặp lại: chạy `python -m studio next`, làm đúng việc nó trả về, rồi gọi lại. Dừng khi nhận `dung`. Không hỏi chủ kênh giữa chừng; việc chỉ họ làm được thì báo bằng `python -m studio stuck "<lý do>"`.

| `do` | Việc phải làm |
|---|---|
| `viet` | Viết một truyện mới theo phần "Viết truyện", lưu vào `save_as`, chạy `python -m studio check <series>` và sửa đến khi "Truyện đạt". |
| `ve` | Chạy `command` **ở chế độ nền**. Lệnh này tự vẽ liên tục và nhận thêm ảnh khi Claude soát xong. Không mở ứng dụng Codex, không tạo chat. |
| `cho` | Codex đang vẽ, chưa có gì để soát. Chờ khoảng 2 phút rồi gọi `next`. |
| `soat` | Mở mọi ảnh trong `pictures` và soát theo phần "Kiểm duyệt". |
| `kiem-cuoi` | Mở `picture`, chạy `python -m studio frames <story> <index>` rồi mở `bai-N/khung-hinh.jpg` (8 khung của video, không cần ffmpeg riêng), đối chiếu `checks`. Đạt thì `python -m studio release <story> <index>`. Chưa đạt thì `redo` đúng ảnh lỗi. |
| `dung` | Kết thúc. Báo chủ kênh một câu: làm được gì, có bài nào chờ duyệt, có gì cần họ xử lý. |

Codex dùng hạn mức gói ChatGPT của chủ kênh. Dây chuyền tự dừng ở ngưỡng trong `studio.config.json`; không tìm cách vượt.

Có bài `cho-duyet` và chủ kênh nhờ đăng: làm theo [DANG-BAI.md](DANG-BAI.md).

# Kiểm duyệt

Claude là chốt chặn cuối trước chủ kênh. Soát từng tệp trong `files`, theo đủ mọi dòng của `checks` và `must_show`. Ảnh thứ hai trong `pictures` là thiết kế đã khóa để so. Chi tiết nhỏ (lắc tay, sẹo, nốt ruồi, số ngón) mà bảng ghép không đủ rõ thì mở ảnh gốc `stories/<story>/images/<file>.png`.

Soát thêm bốn lỗi hay gặp: đếm số tay và số ngón; vật đeo đúng bên trái/phải; chi tiết lời kể nhắc tới có nằm trên vạch cam không; đồ vật đã rơi hay đã trao đi có còn xuất hiện ở chỗ cũ không.

- **Đạt:** `python -m studio ok <story> <file>`. Chỉ dùng khi không thấy lỗi nào.
- **Lỗi:** `python -m studio redo <story> <file> "<cần sửa gì, tiếng Anh, một câu cụ thể>"`.
- **Lỗi mà `redo_left` bằng 0:** lỗi nhẹ thì `python -m studio flag <story> <file> "<lỗi gì, tiếng Việt>"`; chủ kênh sẽ thấy lời này trên trang duyệt. Thiết kế nhân vật hoặc bối cảnh, máu me, trẻ em bị hại, chép nhân vật kênh mẫu: không cho qua, dùng `stuck`.

Thiết kế nhân vật và bối cảnh phải đúng ngay từ đầu: soát xong là khóa, mọi cảnh sau vẽ theo đó và không đổi được nữa.

# Viết truyện

Lấy `stories/ben-pha.json` làm mẫu định dạng. Dùng `niche`, `ideas` trong việc được giao; tránh mọi tên trong `avoid_titles`. Cốt truyện, nhân vật, thực thể phải mới hoàn toàn.

1. 2-4 bài, mỗi bài 15 cảnh. Số cảnh chạy liên tục, mọi bài chung tên và bìa. `series` là tên ngắn không dấu. **Mỗi bài (tập) phải được đặt tên chap** (tối đa 30 ký tự) và tên đó hiện trên ảnh bìa của tập: viết ở `posts[].chap`, hoặc `arc` dạng "Bài 1: Gáo nước" (phần sau dấu hai chấm là tên chap). `check` báo lỗi nếu thiếu.
2. Bài 1: suýt chết trong quá khứ và gặp thực thể → lời dặn kèm một vật → nghề hay cuộc sống hiện tại → một người hiền lành → phá lời dặn → thực thể hóa ra giữ luật → kỳ hạn → manh mối lật ngược.
3. Bài giữa, hoặc nửa đầu bài cuối: mở bằng bằng chứng (camera, dấu, tên) → bí mật gia đình → người thân đã đánh đổi → cái giá tăng lên.
4. Bài cuối: thắng bằng luật đã cài từ bài 1 và việc chỉ người sống làm được → chia tay → cảnh cuối mở vụ mới.
5. Mỗi cảnh một hành động vẽ được. `voiceover` 2-3 câu ngắn, tối đa 34 từ, xen thoại, nghe như người Việt kể chuyện. `label` chỉ dùng cho địa điểm, giờ, tên.
6. `camera`, `action`, `motion`, `look` và mô tả nhân vật viết tiếng Anh. `action` không tả lại mặt, tóc, áo. Chi tiết khóa cần đổi trong một cảnh thì ghi ở `changes`.
7. `mood`: `dem`, `am-phu`, `hoi-tuong`, `am-ap`. Mỗi bài có đúng 3 cảnh `motion`, chọn cảnh rùng rợn nhất. `motion` là một thay đổi nhỏ nhìn thấy được sau một giây (mở mắt, chìa tay, quay đầu), vì Codex vẽ thêm khung thứ hai và video chuyển từ khung đầu sang khung đó.
8. Nhân vật mô tả bằng chi tiết vẽ được, một vật luôn mang theo và có vai trò trong truyện. Vật chỉ đeo một bên tay rất dễ bị vẽ sai bên; nên chọn vật đeo ở cổ, ngực hoặc tóc. Tối đa 7 nhân vật, 7 bối cảnh, mỗi cảnh tối đa 4 người. Không tả nhân vật giống người trong ảnh mẫu.
9. Đồ vật quan trọng xuất hiện nhiều lần (con tàu, chiếc xe, cái hộp) phải tả bằng đúng một cụm từ đầy đủ ở mọi cảnh, gồm chất liệu và điều không được có. Tả chung chung thì mỗi cảnh sẽ ra một kiểu.
10. Bối cảnh (`look`) tả đủ để vẽ lại y hệt: vật gì, ở bên nào, nguồn sáng nào. Cảnh nào cũng phải dùng một bối cảnh đã khai báo.
