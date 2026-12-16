# Cài đặt

1. **Python 3.11 trở lên**, rồi chạy một lần trong thư mục dự án: `python -m pip install --user -r requirements.txt`
2. **Node.js 18 trở lên và Chrome**, rồi chạy một lần: `cd video` và `npm install`. Video do Remotion dựng từ ảnh Codex vẽ (chuyển cảnh mềm, camera trôi chậm, chữ trượt lên). Mỗi bài mất khoảng 7 phút dựng. Nếu Chrome tải kèm Remotion không chạy (đường dẫn dài trên Windows), code tự dùng Google Chrome đã cài.
3. **Codex:** cài ứng dụng Codex (ChatGPT) và đăng nhập. Dây chuyền gọi Codex chạy ngầm, dùng hạn mức gói ChatGPT, không cần khóa API. Mỗi ảnh mất khoảng 2-3 phút; một truyện 4 bài có khoảng 87 ảnh.
4. **Ảnh mẫu:** 16 slide của bài mẫu trong `data/mau/01.jpg` … `16.jpg`. Thư mục này không có trong Git; chuyển máy thì chép theo.
5. **Lịch chạy:** một tác vụ theo lịch trong ứng dụng Claude, với nội dung:

   > Mở thư mục dự án Outdoor Studio, đọc AGENTS.md và .agents/skills/outdoor-studio-production/SKILL.md, rồi chạy trọn "Vòng chạy".

   Tác vụ chỉ chạy khi ứng dụng Claude đang mở và máy không ngủ. Chạy tay một lần trước để cho phép Claude chạy lệnh trong dự án.

## Giới hạn (`studio.config.json`)

| Khóa | Nghĩa |
|---|---|
| `limits.images_per_day` | số ảnh tối đa mỗi ngày; `null` là không giới hạn (hiện đang đặt như vậy; `codex.weekly_stop_percent` vẫn dừng khi gói tuần dùng quá 80%) |
| `limits.auto_redo_per_image` | số lần Claude được yêu cầu vẽ lại một ảnh |
| `limits.posts_waiting` | có từng này bài chờ bạn thì ngừng viết truyện mới |
| `codex.parallel` | số ảnh Codex vẽ cùng lúc |
| `codex.weekly_stop_percent` | ngừng vẽ khi gói ChatGPT đã dùng tới mức này trong tuần |
| `story.moving_scenes` | số cảnh có khung chuyển động trong mỗi bài |

`schedule.daily_times` là 5 giờ đăng mỗi ngày, `schedule.youtube_after_minutes` là độ trễ của YouTube sau TikTok, `limits.posts_scheduled` là số bài hẹn sẵn tối đa trước khi ngừng viết truyện mới.
Ngách được chấm điểm theo lượt xem thật của kênh (`python -m studio stats`), bài mẫu của kênh tham chiếu và gợi ý tìm kiếm YouTube.
