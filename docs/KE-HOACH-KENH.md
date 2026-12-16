# Kế hoạch kênh "Chuyến thuyền âm phủ" (TikTok và YouTube, khán giả Việt)

Ngày 1 là 16/12/2026. Phần cứng của kế hoạch nằm trong `studio.config.json` (mục `plan`); `python -m studio ke-hoach` cho biết hôm nay là ngày mấy, luật nào đang áp dụng, ngách nào được viết, và còn thiếu gì để sang giai đoạn sau. Studio chỉ chọn ngách trong danh sách được phép.

## Số liệu thực tế đầu tiên (một bài, độ tin cậy thấp)
Bài "Bến phà Vàm Trăng" tập 1, đăng 00:50 ngày 16/12:
- YouTube Short: khoảng 1.000 lượt xem trong 4 giờ đầu, 10 thích, 3 người đăng ký, **xem trung bình 17,8%** (video dài 1 phút 54).
- TikTok ảnh: 93 lượt xem, 7 thích sau hơn 10 giờ.

Điều rút ra, và việc làm theo:
1. YouTube đang cho lượt xem gấp hơn 10 lần TikTok với cùng nội dung. Giữ cả hai, nhưng theo dõi sát YouTube trước.
2. Tỷ lệ xem hết 17,8% là thấp cho Short dài gần 2 phút. **Chủ kênh quyết định theo dõi 7 ngày rồi mới quyết định độ dài Short (ngày quyết định 23/12/2026).** Trong lúc đó giữ nguyên độ dài hiện tại; mỗi bài ghi lượt xem và tỷ lệ xem hết (`watch=`) của YouTube để có số liệu so sánh.
3. Bài đăng lúc 00:50, lệch giờ vàng. Từ nay chỉ đăng ở 08:00, 11:30, 15:00, 19:00, 21:30.
4. Caption TikTok chưa có câu hỏi mời bình luận (0 bình luận). Mỗi bài thêm một câu hỏi ở cuối.
5. Một bài chưa đủ kết luận. Kế hoạch chỉ đo ở giai đoạn 1.

## Giai đoạn 1: Khám phá (ngày 1 đến 14)
- Mục tiêu: đủ số liệu để so các ngách. Cần 60 bài đã đăng, 40 bài có số liệu.
- Luật: chỉ viết ở ngách còn ít truyện nhất (mỗi ngách đủ 4 truyện); 5 bài mỗi ngày, xen kẽ truyện; không đổi phong cách ảnh hay cấu trúc bài; chưa bỏ ngách nào; mỗi bài kết bằng chi tiết chưa giải thích và một câu hỏi.
- Ngách: ca đêm, dân gian, đô thị, luật cấm.

## Giai đoạn 2: Học từ số liệu (ngày 15 đến 28)
- Mục tiêu: 150 bài đã đăng, 500 người theo dõi cả hai nền tảng.
- Luật: ngách có từ 5 bài đã đăng mà lượt xem trung vị dưới một nửa mức chung thì ngừng viết; ngách cao điểm được viết nhiều hơn; mỗi lần chỉ đổi một yếu tố (bìa, giờ đăng, độ dài) rồi đo lại.

## Giai đoạn 3: Mở rộng (từ ngày 29)
- Truyện có người đòi tập tiếp thì làm series dài.
- Kiểm tra lại điều kiện kiếm tiền của từng nền tảng trước khi đặt mục tiêu.
- Chỉ thêm định dạng mới khi hai kênh chính đã ổn.

## Cách kế hoạch được áp dụng
- Mỗi lượt chạy hằng giờ bắt đầu bằng `python -m studio ke-hoach` và làm theo `rules`.
- Chọn ngách đi qua `research.best_niche`, chỉ trong ngách được phép của giai đoạn.
- Mỗi lượt đọc số người theo dõi trên hai nền tảng và ghi bằng `python -m studio theo-doi`.
- Đủ mục tiêu thì `ready_for_next` thành true; chủ kênh quyết định có sang giai đoạn sau sớm hay không.
