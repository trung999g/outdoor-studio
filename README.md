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
4. Sau hai ngày trang sẽ hỏi lượt xem. Đủ 10 bài thì giờ đăng dựa trên số liệu của kênh.

Cài đặt: [docs/SETUP.md](docs/SETUP.md). Đổi tên kênh, ngách, số cảnh chuyển động, giới hạn mỗi ngày: `studio.config.json`.

Trang web cũ (`*.html` ở thư mục gốc) và Supabase không tham gia quy trình này.

## Đăng TikTok và YouTube Shorts

Nhắn Claude "đăng bài 1". Claude chuẩn bị cả hai trang rồi hỏi bạn một lần; bạn đồng ý thì mới đăng. Bản Short dùng nhạc ở mục `music` trong `studio.config.json` và tự ghi nguồn trong mô tả. Muốn một truyện dùng nhạc khác thì đặt tệp mà kênh có quyền sử dụng vào `stories/<tên truyện>/nhac.mp3`, ghi nguồn trong `nhac.txt` cạnh đó.
