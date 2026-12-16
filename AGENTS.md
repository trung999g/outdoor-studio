# Outdoor Studio

Dây chuyền tự động làm truyện kinh dị Việt kể bằng ảnh cho TikTok. **Claude viết và kiểm duyệt, Codex vẽ, chủ kênh chỉ kiểm tra thủ công sau khi đăng; không có bước chờ duyệt.**

Chạy dây chuyền hoặc viết truyện: đọc `.agents/skills/outdoor-studio-production/SKILL.md` và làm đúng theo đó.

| Tệp | Việc |
|---|---|
| `studio/research.py` | chấm điểm ngách (số liệu thật của kênh, kênh mẫu, gợi ý tìm kiếm), luân phiên |
| `studio/story.py` | kiểm tra truyện, khóa thiết kế, dựng prompt, ghép slide và video |
| `studio/codex.py` | gọi Codex chạy ngầm, đính kèm ảnh mẫu phong cách |
| `studio/jobs.py` | hàng việc: vẽ song song, soát ảnh, khóa, kiểm cuối |
| `video/` | dự án Remotion (`Story`, 1080×1920, 30 fps): Codex vẽ ảnh, Remotion chỉ lo chuyển động và chuyển cảnh. Cần `npm install` trong thư mục này |
| `studio/review.py`, `review.html` | trang duyệt trên máy, `http://127.0.0.1:8790` |
| `studio/short.py` | bản YouTube Short có nhạc nền có giấy phép, kèm ghi nguồn |
| `studio/progress.py` | mốc tiến độ từng chap (khóa thiết kế, 25/50/75/100% ảnh, ghép, kiểm cuối, hẹn giờ, đăng); `python -m studio news` đưa ra các dòng chưa báo; mục "Tiến độ các chap" trên trang duyệt |
| `studio/ops.py` | khóa một lượt chạy (`lock`, `unlock`), nhật ký sự kiện và `thong-ke` (tỷ lệ vẽ lại), `don-dep` xóa bản ảnh cũ và video bài đã đăng quá 7 ngày |
| `studio/kehoach.py` | kế hoạch kênh (`studio.config.json` mục `plan`): ngày thứ mấy, giai đoạn, luật, ngách được phép viết, mục tiêu để chuyển giai đoạn; `python -m studio ke-hoach`, `theo-doi`; docs/KE-HOACH-KENH.md |
| `studio/engage.py` | nhớ bình luận đã thả cảm xúc (không thả lại), hạn mức mỗi lượt và mỗi ngày; việc bấm do Claude làm trên TikTok Studio và YouTube Studio của chính kênh |
| `studio/insight.py` | phân tích lượt xem bài đã đăng, đoán nguyên nhân thành công hay thất bại, gợi ý; ghi `stories/phan-tich/bao-cao.json`, hiện ở mục riêng trên trang duyệt |
| `studio/schedule.py` | 5 giờ đăng cố định mỗi ngày và các giờ trống kế tiếp |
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
- Đăng bài theo `DANG-BAI.md` trong thư mục skill. TikTok đăng ảnh slide để người xem tự vuốt, không đăng video; YouTube Shorts mới đăng video. Bìa nào cũng phải có số tập. Mọi tập của một truyện dùng đúng một âm thanh, là âm thanh của tập trước. Thứ Hai đến Thứ Sáu 08:00-18:00 giờ Việt Nam không chụp hay hiển thị ảnh trình duyệt khi thao tác (xem DANG-BAI.md). Từ 16/12/2026 chủ kênh cho phép **đăng tự động, không hỏi từng bài**: bài qua kiểm cuối và không có cảnh báo thì Claude hẹn giờ bằng Schedule của TikTok và YouTube (5 bài mỗi ngày, xen kẽ các truyện, theo `python -m studio plan`), xem mục "Đăng tự động" trong `DANG-BAI.md`. Bài có cảnh báo vẫn giữ lại chờ chủ kênh. Không sửa giới hạn ảnh, không bấm duyệt thay chủ kênh trên trang duyệt, không sửa `state.json` hay `khoa.json` bằng tay.
- Không cào TikTok của người khác. Bài tham chiếu ghi tay vào `data/reference_posts.json`. Riêng số liệu của **chính kênh** (lượt xem, thích, bình luận, chia sẻ, lưu) được đọc từ TikTok Studio và YouTube Studio bằng Claude in Chrome, chỉ đọc, 2 giờ một lần, ghi bằng `python -m studio stats`, rồi `python -m studio insight`; xem mục "Phân tích" trong `DANG-BAI.md`.
- Không đổi giới hạn trong `studio.config.json` khi chủ kênh chưa yêu cầu.

Chạy `python -m unittest discover -s tests` trước khi commit.
