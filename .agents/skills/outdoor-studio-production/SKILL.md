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

**Ngách "Giải mã bí ẩn có thật"** (chủ kênh, 19/12/2026) không dùng cốt ở mục 2-4 dưới đây. Xem mẫu `stories/nui-tau.json` và làm theo:
   - Tìm đọc ít nhất 3 bài báo hay tài liệu thật trước khi viết, ghi vào `sources` (`name`, `url`); `check` từ chối nếu thiếu. Không có nguồn thì đổi đề tài, không tự nghĩ ra chi tiết, số liệu hay lời nói.
   - Mạch kể: kết quả gây tò mò → lời đồn → người ta đã làm gì → manh mối → ai đã kiểm chứng → một phép tính hay kiến thức làm lộ lỗ hổng → điều đã biết, điều chưa biết → câu hỏi. Bài giữa phải có ít nhất một phát hiện mà chỉ đọc lời đồn thì không thấy.
   - Việc được báo chí, chính quyền ghi nhận thì kể thẳng. Lời người trong cuộc thì nói "cụ kể", "nhóm tìm kiếm nói". Lời đồn thì nói là lời đồn. Các nguồn lệch nhau thì chỉ dùng phần khớp.
   - Không nêu tên, không vẽ mặt người có thật: vẽ từ phía sau. Không chọn vụ án, tai nạn có nạn nhân thật. Người dẫn chuyện là Khải trong `nui-tau.json`, dùng lại đúng mô tả khóa ấy để khán giả nhớ mặt.
   - Mô tả bài và hashtag do mã tự ghi nguồn.

1. **Viết kịch bản trước, đếm ảnh sau.** 2-4 bài, mỗi bài 12-16 cảnh tùy nội dung, không độn cho đủ. Tách lời kể thành các nhịp; mỗi lần đổi nơi, đổi người đang làm, hay lộ một manh mối là một cảnh mới. Cảnh có hai hành động nối nhau thì tách làm hai; cảnh chỉ nhắc lại cảnh trước thì gộp. Số cảnh chạy liên tục, mọi bài chung tên và bìa. `series` là tên ngắn không dấu. **Mỗi bài (tập) phải được đặt tên chap** (tối đa 30 ký tự) và tên đó hiện trên ảnh bìa của tập: viết ở `posts[].chap`, hoặc `arc` dạng "Bài 1: Gáo nước" (phần sau dấu hai chấm là tên chap). `check` báo lỗi nếu thiếu.
2. Bài 1: suýt chết trong quá khứ và gặp thực thể → lời dặn kèm một vật → nghề hay cuộc sống hiện tại → một người hiền lành → phá lời dặn → thực thể hóa ra giữ luật → kỳ hạn → manh mối lật ngược.
3. Bài giữa, hoặc nửa đầu bài cuối: mở bằng bằng chứng (camera, dấu, tên) → bí mật gia đình → người thân đã đánh đổi → cái giá tăng lên.
4. Bài cuối: thắng bằng luật đã cài từ bài 1 và việc chỉ người sống làm được → chia tay → cảnh cuối mở vụ mới.
5. Mỗi cảnh một hành động vẽ được. `voiceover` 2-3 câu ngắn, tối đa 34 từ, xen thoại, nghe như người Việt kể chuyện. `label` chỉ dùng cho địa điểm, giờ, tên.
6. `camera`, `action`, `motion`, `look` và mô tả nhân vật viết tiếng Anh. `action` không tả lại mặt, tóc, áo. Chi tiết khóa cần đổi trong một cảnh thì ghi ở `changes`.
7. `mood`: `dem`, `am-phu`, `hoi-tuong`, `am-ap`. **Số ảnh do nội dung quyết định**, ghi ở từng cảnh để Codex tự vẽ đúng số đó:
   - **1 ảnh** (không có `motion`): cảnh tĩnh, kể, nhìn, bối cảnh. Chuyển động lấy từ máy quay.
   - **2 ảnh** (`motion` là một câu): có một thay đổi nhỏ, rõ: mở mắt, chìa tay, đèn tắt, nước dâng.
   - **3-4 ảnh** (`motion` là danh sách 2-3 câu, theo thứ tự): hành động có giai đoạn, ví dụ bóng người quay đầu rồi nhìn thẳng. Ảnh sau vẽ từ ảnh ngay trước (`dong-07`, `dong-07-2`, `dong-07-3`). Chỉ dùng cho 1-2 cảnh đỉnh điểm mỗi bài và lời kể từ 5 giây trở lên.
   - Đặt `khung_dong` của bài đúng bằng số cảnh có `motion`. Mức hợp lý: 4-6 cảnh với bài ngắn, 6-8 cảnh mỗi chương phim dài. `check` báo lỗi nếu viết nhiều hơn số đã ghi, vì phần dư sẽ không được vẽ.
   - **Cách viết `motion`:** tiếng Anh, mỗi câu nêu bộ phận hay vật nào + đổi theo hướng nào + tới mức nào. Đúng: "his left eye opens and looks straight at the viewer". Sai: "he moves", "something appears". Chỉ một thay đổi mỗi câu; không đổi góc máy, khuôn mặt, trang phục, số người hay bối cảnh. Danh sách nhiều câu là các mốc của cùng một động tác.
   - **`may_quay`** (tùy chọn) là chuyển động máy do Remotion làm, không tốn ảnh: `day-vao` (áp sát, căng thẳng), `keo-ra` (lộ ra sự cô độc), `sang-trai`, `sang-phai`, `len`, `xuong` (lia để lộ vật), `rung` (hoảng loạn, cửa sầm), `dung-yen` (nín thở trước cú giật). Không dùng một kiểu quá hai cảnh liền nhau. Ảnh của cảnh nhiều `motion` thì chọn `dung-yen` hoặc `day-vao` để mắt theo kịp.
   - **Truyện mới luôn đặt `"chuyen_dong": "phim"`** (mẫu `stories/kho-long-binh.json`). Khi đó mọi cảnh phải có 2-3 câu `motion`, `khung_dong` không cần ghi. Mỗi câu là một tư thế lớn, nhìn rõ trên điện thoại: "He snatches the hand back to his chest and turns his head sharply to the left", "Three fireballs rise along both sides of the road". Không viết "ánh đèn đổi nhẹ".
   - Codex chỉ vẽ các tư thế. `studio/motion.py` tính mọi khung hình ở giữa nên tay, đầu, xe, lửa di chuyển thật. Hai tư thế cách nhau quá xa hoặc đổi góc máy thì máy phải cắt nhanh, mất chuyển động: chỉ đổi khoảng một phần mười khung hình mỗi bước.
   - **Lồng tiếng:** viết `giong` và `doc` ngay khi viết truyện (mẫu: `phan-tich-ngach-moi/giong-nha-ho-hua.py`). Ghép các lời trong `doc`, bỏ phần trong ngoặc vuông, phải đúng bằng `voiceover`. Chỉ dẫn bằng tiếng Anh, đổi theo tâm trạng trong từng cảnh: `[whispers]`, `[trembling]`, `[sad]`, `[stern]`, `[gasps]`, `[screaming]`, `[slowly]`, `[pause]`, `[curious]`, `[exhales]`; mỗi lời 1-2 chỉ dẫn, đỉnh điểm mới được hét. Đổi lời kể thành lời thoại khi có thể ("Cô về rồi!" do người hầu hét). Việc `{"do": "giong"}` đưa sẵn `text` và `voices`: vào `https://vibi.pro/app/dialogue`, đặt từng Speaker đúng giọng, model Eleven v3, Vietnamese, **Stability: Creative**, tên tác vụ `<truyện>-<bài>`, Generate, tải về ở History, chép vào `save_as`. Khoảng 1.500 điểm mỗi bài. `next` tự nghe lại, khớp từng từ và báo lỗi nếu đọc thiếu.
   - **Nhạc:** chọn bài hợp không khí truyện loại CC0 không cần ghi công (`data/nhac/cc0/`, thêm bài từ kho FreePD trên archive.org), đặt bằng `python -m studio doi-nhac <truyện> "<tệp>"`. Không dùng nhạc CC BY nữa: nhạc đó bắt buộc ghi công trong mô tả. Sau khi tạo `short.mp4`, đo nhạc trong khoảng nghỉ của giọng: phải thấp hơn giọng 8-12 dB.
8. Nhân vật mô tả bằng chi tiết vẽ được, một vật luôn mang theo và có vai trò trong truyện. Vật chỉ đeo một bên tay rất dễ bị vẽ sai bên; nên chọn vật đeo ở cổ, ngực hoặc tóc. Tối đa 7 nhân vật, 7 bối cảnh, mỗi cảnh tối đa 4 người. Không tả nhân vật giống người trong ảnh mẫu.
9. Đồ vật quan trọng xuất hiện nhiều lần (con tàu, chiếc xe, cái hộp) phải tả bằng đúng một cụm từ đầy đủ ở mọi cảnh, gồm chất liệu và điều không được có. Tả chung chung thì mỗi cảnh sẽ ra một kiểu.
10. Bối cảnh (`look`) tả đủ để vẽ lại y hệt: vật gì, ở bên nào, nguồn sáng nào. Cảnh nào cũng phải dùng một bối cảnh đã khai báo.
