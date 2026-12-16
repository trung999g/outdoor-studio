# Outdoor Studio

Dây chuyền làm truyện kinh dị Việt kể bằng ảnh cho TikTok. Claude viết và kiểm duyệt, Codex vẽ, bạn chỉ duyệt và đăng.

```text
Claude: tìm ngách → viết truyện, prompt ──→ soát thiết kế → KHÓA ──→ soát từng cảnh → kiểm cuối
Codex:                      └→ vẽ nhân vật, bối cảnh ┘      └→ vẽ cảnh, khung hình ┘
Remotion:                                                    dựng video mượt từ ảnh Codex (thư mục video/)
Bạn:                                                                          duyệt → đăng → nhập lượt xem
```

## Việc của bạn

Bấm đúp `Duyet-bai.cmd`. Trang duyệt mở trên máy bạn:

1. Xem slide. Ảnh nào chưa ổn thì bấm **Vẽ lại** và ghi cần sửa gì.
2. Bấm **Duyệt bài này**.
3. Đến giờ gợi ý: **Chép caption**, **Mở thư mục slide**, đăng lên TikTok, rồi bấm **Tôi đã đăng**.
4. Mục "Phân tích lượt xem" ở đầu trang đánh giá từng bài đã đăng, đoán nguyên nhân và gợi ý; mục "Tiến độ các chap" cho biết truyện nào đang làm tới đâu.

Cài đặt: [docs/SETUP.md](docs/SETUP.md). Đổi tên kênh, ngách, số cảnh chuyển động, giới hạn mỗi ngày: `studio.config.json`.

`index.html` là trang giới thiệu kênh. Các trang web cũ và Supabase đã được xóa.

## Đăng TikTok và YouTube Shorts

Bài đã qua kiểm cuối và không có cảnh báo được Claude tự hẹn giờ trên TikTok và YouTube (5 bài mỗi ngày, xen kẽ các truyện, theo `python -m studio plan`). Bài có cảnh báo thì chờ bạn: nhắn Claude "đăng bài 1" để chuẩn bị và hẹn giờ. Bản Short dùng nhạc ở mục `music` trong `studio.config.json` và tự ghi nguồn trong mô tả. Muốn một truyện dùng nhạc khác thì đặt tệp mà kênh có quyền sử dụng vào `stories/<tên truyện>/nhac.mp3`, ghi nguồn trong `nhac.txt` cạnh đó.
