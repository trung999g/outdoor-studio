# Nối YouTube để máy tự đăng (làm một lần, khoảng 10 phút)

Chủ kênh tự làm các bước này, vì chúng tạo khóa truy cập và cấp quyền cho tài khoản.

1. Mở https://console.cloud.google.com bằng tài khoản Google đang quản lý kênh Thuyền âm phủ. Tạo một project, tên tùy ý.
2. Vào **APIs & Services → Library**, tìm **YouTube Data API v3**, bấm **Enable**.
3. Vào **Google Auth Platform** (hoặc **OAuth consent screen**): chọn **External**, điền tên ứng dụng và email của bạn.
4. Ở mục **Audience**, bấm **Publish app** để chuyển sang **In production**. Để ở chế độ Testing thì quyền hết hạn sau 7 ngày và phải nối lại.
5. Vào **Clients → Create client**, chọn loại **Desktop app**, rồi tải tệp JSON về. Không dán nội dung tệp vào khung chat.
6. Đổi tên tệp thành `youtube-ung-dung.json` và đặt vào `stories/nhat-ky/`. Thư mục này không đưa lên Git.
7. Chạy `python -m studio youtube-login`. Trình duyệt mở ra: chọn đúng kênh **Thuyền âm phủ**. Google sẽ cảnh báo ứng dụng chưa xác minh, vì đây là ứng dụng riêng của bạn; mở **Advanced** để đi tiếp, rồi tích cả hai quyền và đồng ý.

Lệnh tự kiểm tra kênh. Chọn nhầm kênh cá nhân thì nó báo lỗi và không lưu gì.

Sau đó `python -m studio youtube` tải mọi bài và phim đã xong, bật khai báo nội dung tổng hợp, chọn "không dành cho trẻ em", và để YouTube tự công khai đúng giờ. Muốn ngắt: https://myaccount.google.com/permissions, rồi xóa `stories/nhat-ky/youtube-khoa.json`.
