# Outdoor Studio

Dây chuyền tự động làm truyện kinh dị Việt kể bằng ảnh cho TikTok. **Claude viết và kiểm duyệt, Codex vẽ, chủ kênh duyệt và đăng.**

Chạy dây chuyền hoặc viết truyện: đọc `.agents/skills/outdoor-studio-production/SKILL.md` và làm đúng theo đó.

| Tệp | Việc |
|---|---|
| `studio/research.py` | chấm điểm ngách, luân phiên |
| `studio/story.py` | kiểm tra truyện, khóa thiết kế, dựng prompt, ghép slide và video |
| `studio/codex.py` | gọi Codex chạy ngầm, đính kèm ảnh mẫu phong cách |
| `studio/jobs.py` | hàng việc: vẽ song song, soát ảnh, khóa, kiểm cuối |
| `video/` | dự án Remotion (`Story`, 1080×1920, 30 fps): Codex vẽ ảnh, Remotion chỉ lo chuyển động và chuyển cảnh. Cần `npm install` trong thư mục này |
| `studio/review.py`, `review.html` | trang duyệt trên máy, `http://127.0.0.1:8790` |
| `studio/short.py` | bản YouTube Short có nhạc nền tự tổng hợp |
| `studio/schedule.py` | giờ đăng gợi ý từ lượt xem của kênh |
| `data/mau/` | 16 slide mẫu để Codex học nét vẽ. Chỉ để trong máy, không đăng lại, không đưa vào Git |
| `stories/<tên>.json` | nội dung truyện. `stories/<tên>/` là ảnh, slide, trạng thái; không đưa vào Git |

## Thứ tự bắt buộc cho mỗi truyện

1. Viết truyện, mô tả đủ mọi nhân vật và bối cảnh.
2. Codex vẽ thiết kế từng nhân vật, từng bối cảnh.
3. Claude soát. Đạt hết thì **khóa** cả lời mô tả lẫn ảnh (`khoa.json`). Chưa khóa thì chưa vẽ cảnh nào.
4. Codex vẽ bìa, các cảnh và khung chuyển động, luôn kèm ảnh mẫu phong cách và ảnh thiết kế đã khóa.
5. Claude soát từng ảnh, rồi kiểm cuối slide và video.
6. Chỉ bài đã qua kiểm cuối mới tới chủ kênh.

## Quy tắc

- Ảnh theo sát phong cách kênh mẫu: nét vẽ, mắt, tóc, màu, ánh sáng, khung chữ. Nhân vật, thực thể, trang phục, cốt truyện, lời kể phải là của mình.
- Truyện hư cấu. Không máu me, không trẻ em bị hại, không người thật.
- Codex chạy ngầm bằng `python -m studio draw`, không mở chat mới trong ứng dụng Codex. Không dùng Kling.
- Đã khóa thì không sửa. Mọi prompt do code ghép, không viết lại bằng tay.
- Đăng bài theo `DANG-BAI.md` trong thư mục skill. TikTok đăng ảnh slide để người xem tự vuốt, không đăng video; YouTube Shorts mới đăng video. Bìa nào cũng phải có số tập. Chỉ bấm Post hoặc Publish khi chủ kênh đồng ý trong khung chat cho đúng bài đó; lần chạy theo lịch chỉ báo bài sẵn sàng. Không bấm duyệt thay chủ kênh, không sửa `state.json` hay `khoa.json` bằng tay.
- Không cào TikTok tự động. Bài tham chiếu ghi tay vào `data/reference_posts.json`.
- Không đổi giới hạn trong `studio.config.json` khi chủ kênh chưa yêu cầu.

Chạy `python -m unittest discover -s tests` trước khi commit.
