# Kế hoạch thử nghiệm 7 ngày kéo traffic (18/12 đến 24/12/2026)

Mục tiêu: tìm yếu tố làm tăng giữ chân và lượt xem tự nhiên. Không mua view, không bot, không tài khoản ảo, không tự tương tác giả.

## Mốc đo hiện tại (17/12 13:05, đọc từ Studio)
- YouTube: 4 người đăng ký; 28 ngày: 1,4K xem; Short vuốt đi 82-90%, xem trung bình ~17%. Đợt 16/12: 1.139 / 770 / 268 xem; các bài 17/12: 0-16 xem (Mâm giỗ tập 1: 288).
- TikTok: 1 người theo dõi; 7 ngày: 102 xem; phim 10:40 xem hết 0,8%, đa số rời ở giây 2; bài 17/12 sáng 2-3 xem.
- Không có cảnh báo hạn chế ở hai nền tảng.

## Chỉ số mục tiêu (đo bằng Studio)
1. YouTube Short: "Stayed to watch" từ ~15% lên ≥ 35%; % xem trung bình ≥ 40%.
2. TikTok: tỉ lệ rời ở giây 2 dưới 50%; xem hết ≥ 10%.
3. Người đăng ký / 1.000 lượt xem ≥ 5.
4. Lượt xem 24 giờ đầu mỗi bài (so với bài đối chứng cùng truyện).

## Quy tắc thử nghiệm
- Mỗi bài chỉ đổi MỘT yếu tố; có bản đối chứng (cùng truyện, khác một yếu tố).
- 3 bài mỗi ngày (11:30, 19:00 TikTok / 20:30 YouTube, 21:30), mỗi ngày đúng một phim dài hoặc cắt từ phim dài; không đăng 2 bài sát giờ nhau.
- Đọc số liệu bằng tác nhân chỉ-đọc lúc 10:00 và 22:00 mỗi ngày, ghi vào `python -m studio stats`, chạy `insight`.
- Việc chủ kênh làm tay (tôi không được làm): trả lời bình luận, vào nhóm/cộng đồng truyện ma, chọn tệp video 893 MB trên TikTok Studio.
- Chi phí giọng Vibi: ~1.700-2.200 điểm/chương dài; Short có giọng ~1.000-1.700 điểm/bài. Ngân sách 7 ngày ≤ 35.000 điểm (đang còn ~113K).

## Lịch
| Ngày | Yếu tố thử | Nội dung | Đọc kết quả |
|---|---|---|---|
| 18/12 | Nền: bỏ "Tập N" khỏi tiêu đề, hook 1 giây | Sao Mai (TikTok 19:00, YouTube 20:30 đã hẹn). Cắt 2 Short 60 giây có giọng từ Sao Mai chương 1 (hai hook khác nhau) | 22:00 |
| 19/12 | Giọng đọc vs không giọng | Cùng một truyện cũ: 1 Short ảnh+nhạc (đối chứng) và 1 Short có giọng Vibi + phụ đề | 22:00 + 10:00 hôm sau |
| 20/12 | Độ dài (T1) + P1/P2 sát nhau (T2) | Cùng truyện: bản 45-75 giây vs bản 120 giây (đều có giọng); một truyện đăng P1 và P2 cách 2-6 phút | 22:00 |
| 21/12 | Kiểu tiêu đề + lặp T2 | Câu hỏi ("Ai ăn bát cơm này?") vs khẳng định; đăng sát nhau lặp lại trên truyện thứ hai | 22:00 |
| 22/12 | Mở bài | Cảnh mặt/nhìn thẳng ống kính vs chữ lớn | 22:00 |
| 23/12 | Giờ đăng | Cùng loại bài ở 11:30, 19:00, 21:30 | 22:00 + chốt độ dài Short (quyết định đã hẹn 23/12) |
| 24/12 | Tổng kết | Bảng so sánh; giữ yếu tố thắng, bỏ yếu tố thua; chọn 2 thử nghiệm tuần sau | 10:00 |

## Thử nghiệm bổ sung (chủ kênh thêm 17/12, rút từ nghiên cứu kênh mẫu)
- **T1. Short 45-75 giây có giọng đọc, mở bằng luật cấm hoặc nhân vật dân gian quen thuộc** (ví dụ kiểu "Đừng ... khi ..."): chạy từ 19/12 thay cho bản 60 giây ở thử nghiệm độ dài, đối chứng với bản 120 giây. Đo: tỉ lệ ở lại xem, % xem trung bình, xem hết trên TikTok.
- **T2. Đăng P1 và P2 sát nhau (cách 2-6 phút)** thay vì cách nhiều giờ, như kênh mẫu đã làm (bài cao nhất của họ đạt 589.000 xem). Làm trên 2 truyện: một truyện đăng sát nhau, một truyện giữ cách giờ như cũ. Chạy 20/12 và 21/12. Đo: lượt xem P2 so với P1, tỉ lệ người xem sang P2, số theo dõi mới.
- Ghi chú: các con số trong blog hướng dẫn chưa kiểm chứng; kết luận chỉ dựa trên số liệu kênh mình. Ngoài ra, chủ kênh tự khảo sát 5-10 kênh truyện ma Việt mới lập dưới 2 tháng đã có nhiều đăng ký (xem tiêu đề, độ dài, nhịp đăng) và gửi tôi để bổ sung.

## Phim dài song song
- Đà Lạt: chờ vẽ xong ảnh rồi tạo giọng (giọng có sẵn Vibi), dựng theo chuỗi Sao Mai (hook 5-6 giây, âm thanh theo từng từ có hiệu chuẩn mức, nhãn kênh), đăng TikTok trước và YouTube video thường sau.
- Mỗi phim dài đăng kèm 2-3 Short cắt từ phim, gắn liên kết sang phim dài ở phần "video liên quan" của YouTube.

## Quyết định cuối kỳ (24/12)
- Short có giọng vs không giọng: giữ bản thắng cho mọi truyện sau.
- 60 vs 120 giây: chốt độ dài mặc định.
- Giờ vàng thật của kênh: thay `schedule.daily_times` theo số liệu.
