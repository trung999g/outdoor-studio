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
- **Ngách và sản phẩm chạy liên tục, không chờ chủ kênh (17/12/2026):** luôn tự tìm ngách mới (học cấu trúc kênh mẫu, số liệu thật của kênh, `python -m studio news`/`research`) và tự tạo sản phẩm mới (truyện ngắn, phim dài nhiều giọng, Short cắt từ phim) liên tục; không chờ chủ kênh xác nhận, không dừng để hỏi, không cần chủ kênh ra yêu cầu từng việc. Hết việc này thì nối việc kế, ngách nào cạn thì tìm ngách khác. Chỉ báo kết quả khi xong. Các giới hạn an toàn khác vẫn giữ: không cày view, không đổi `studio.config.json`, không commit/push, không chi tiền, không sao chép nội dung kênh mẫu.
- **Làm việc song song, không nằm chờ (chủ kênh, 17/12/2026):** khi Codex đang vẽ ảnh, Remotion/ffmpeg đang dựng video, Vibi đang tạo giọng hoặc đang chờ khóa studio thì không đứng chờ; làm ngay việc khác không đụng cùng tệp: thu thập và phân tích ngách, đọc số liệu kênh, viết trước prompt ảnh/bối cảnh/nhân vật, viết truyện hay kịch bản kế tiếp, soạn tiêu đề, mô tả, hook, kế hoạch âm thanh, kiểm duyệt lô ảnh đã xong. Việc chờ chạy ở nền, không quay lại hỏi chủ kênh.
- **Đúng giờ thì đăng công khai ngay (chủ kênh, 17/12/2026, thay quy tắc cũ về Schedule):** không dùng nút Schedule của TikTok/YouTube và không tải sẵn rồi để chế độ riêng tư/hẹn giờ. Đến đúng khung giờ vàng thì tải lên và bấm đăng, bài Public ngay lúc đó. Bài đã sẵn sàng sau khung giờ thì chờ khung kế tiếp còn trống, không đăng ngay giữa hai khung. Bài đã hẹn giờ từ trước thì để nguyên.
- Đăng bài theo `DANG-BAI.md` trong thư mục skill. TikTok đăng ảnh slide để người xem tự vuốt, không đăng video; YouTube Shorts mới đăng video. Bìa nào cũng phải có số tập. Mọi tập của một truyện dùng đúng một âm thanh, là âm thanh của tập trước. Thứ Hai đến Thứ Sáu 08:00-18:00 giờ Việt Nam không chụp hay hiển thị ảnh trình duyệt khi thao tác (xem DANG-BAI.md). Từ 16/12/2026 chủ kênh cho phép **đăng tự động, không hỏi từng bài**: bài qua kiểm cuối và không có cảnh báo thì Claude hẹn giờ bằng Schedule của TikTok và YouTube (5 bài mỗi ngày, xen kẽ các truyện, theo `python -m studio plan`), xem mục "Đăng tự động" trong `DANG-BAI.md`. Bài có cảnh báo vẫn giữ lại chờ chủ kênh. Không sửa giới hạn ảnh, không bấm duyệt thay chủ kênh trên trang duyệt, không sửa `state.json` hay `khoa.json` bằng tay.
- Không cào TikTok của người khác. Bài tham chiếu ghi tay vào `data/reference_posts.json`. Riêng số liệu của **chính kênh** (lượt xem, thích, bình luận, chia sẻ, lưu) được đọc từ TikTok Studio và YouTube Studio bằng Claude in Chrome, chỉ đọc, 2 giờ một lần, ghi bằng `python -m studio stats`, rồi `python -m studio insight`; xem mục "Phân tích" trong `DANG-BAI.md`.
- Truyện video (ngách phim): mỗi nhân vật phải có hồ sơ định hướng trước khi khóa: tuổi, nghề, tính cách, **quê quán (tỉnh/thành, miền)**, cách nói. Quê quán và tuổi quyết định giọng đọc trên Vibi; hồ sơ được khóa cùng thiết kế nhân vật. Thiếu quê quán thì chưa chọn giọng, chưa khóa. Tiêu đề mọi bài phải hấp dẫn, gây tò mò (2-3 phương án, chọn cái tò mò nhất). Nhịp đăng: mỗi ngày ít nhất 1 video ngách phim (đăng video cả YouTube lẫn TikTok) cộng 4 bài ngách ảnh.
- Video dài (ngách phim) phải có hook 5-6 giây ở đầu bản ghép đầy đủ (chủ kênh đã bắt rút từ 8,4 giây xuống 5,9 giây): khoảnh khắc đáng sợ nhất + câu chữ lớn + tiếng trích từ chính giọng truyện, rồi mới tới bìa và lời dẫn. Quy tắc dựng hook (chủ kênh yêu cầu sửa 17/12/2026): (1) nhịp đổi hình khớp mốc âm thanh, không cho hình chạy nhanh hơn tiếng; (2) tiếng gõ nhanh, khô, dứt khoát, cách nhau khoảng 0,3 giây; (3) có nhịp lặng ngắn ngay trước cú nổ, rồi cú nổ trùng đúng lúc cắt hình; (4) âm thanh không được bị cắt ngang ở cuối hook, phải ngân tiếp và tắt dần qua bìa chương 1 (dựng đuôi riêng rồi trộn vào đầu chương); (5) khung hình đầu không được trắng hay trống, phải có hình tối và chữ; (6) Claude tự kiểm hook (đo mức âm theo từng 0,1 giây, đối chiếu mốc âm thanh với mốc cắt hình, xem bảng khung hình) cho tới khi đủ cảm giác hook thật rồi mới dựng và đăng bản đầy đủ. Mã mẫu: `phan-tich-ngach-moi/hook5.py`.
- Video dài (ngách phim) có âm thanh phụ chân thực bám lời thoại và cốt truyện (bước chân, ngân vang, mèo, chó, gió, sấm, cửa...): lập bảng cue theo cảnh, trộn nhỏ hơn giọng đọc ít nhất 12 dB; mẫu tải về phải được chủ kênh đồng ý và ghi nguồn.
- Âm thanh phụ của video dài phải nghe được thật, không chỉ nhắc trong lời thoại (chủ kênh phàn nàn 17/12/2026): mọi cảnh có nền phòng/hành lang/sảnh và tiếng động theo hành động; mọi chỗ lời thoại nói đến tiếng vọng, tiếng nói qua tường, ru, thì thầm, loa phát thì phải có âm thanh thật: bóp tiếng (lowpass) chính câu đó trong giọng đọc, thêm bản vang ướt trễ nhẹ, tiếng ru dựng bằng tổng hợp. Nhỏ hơn giọng đọc nhưng đủ nghe rõ; nếu chủ kênh báo chưa nghe thấy thì tăng âm lượng. Có limiter để không vỡ tiếng. Mã mẫu: `phan-tich-ngach-moi/am-thanh-phu.py` và `am-thanh-phu2.py`.
- Thiết kế âm thanh phải chi tiết theo từng câu thoại (chủ kênh yêu cầu 17/12/2026, áp dụng cho mọi ngách mới): đọc kỹ lời kể từng cảnh, mỗi chỗ nhắc tới một hành động có tiếng (gõ cửa, bước chân, mở cửa, đũa chạm bát, chuông điện thoại, ghế kéo, thở dài...) phải có âm thanh thật đặt đúng thời điểm từ đó trong câu, xen cùng lời thoại chứ không dồn vào đầu hay cuối cảnh; dùng mốc thời gian từng từ trong `giong/chuongN-tu.json` để đặt cue. Ví dụ "gõ cửa" thì tiếng gõ phải vang lên ngay ở từ đó, đúng số lần được kể.
- Quy tắc hiển thị ảnh (chủ kênh đổi 17/12/2026, thay quy tắc khung giờ T2-T6 08:00-18:00): **bất kể giờ nào**, máy thực thi (máy chạy dây chuyền này) luôn hiển thị bình thường (ảnh, chụp màn hình, trình duyệt); còn khi chủ kênh theo dõi từ máy remote/thiết bị khác thì KHÔNG đưa ảnh, ảnh chụp màn hình, video hay tệp hình ra (không dùng SendUserFile cho ảnh/video), chỉ báo bằng chữ. Soát ảnh có thể tự xem trên máy thực thi hoặc giao tác nhân phụ; báo kết quả bằng chữ.
- Video dài (ngách phim) dán nhãn kênh "CHUYẾN THUYỀN ÂM PHỦ · @thuyenamphu.ve02" vào từng phân cảnh để chống sao chép: chữ trắng mờ, đổi vị trí theo từng cảnh, tránh thanh trên và nút phải của TikTok; bìa chương đã có nhãn nên không dán thêm. Mã mẫu: `phan-tich-ngach-moi/dan-nhan.py`.
- Bản video đăng phải giữ nguyên chất lượng, không nén thêm (crf 15-16 khi buộc phải dựng lại hình); không gửi bản nén cho chủ kênh trừ bản xem thử nhỏ, và nói rõ đó là bản xem thử.
- Thứ tự đăng phim dài: TikTok đăng trước (mô tả TikTok nhắc xem trọn trên YouTube), YouTube hẹn lịch sau khi hạn mức tải lên trong ngày được mở lại. Khi YouTube báo "Daily upload limit reached" thì dừng, không bấm Verify, không nhập số điện thoại hay mã.
- Âm thanh phụ phải được hiệu chuẩn mức tuyệt đối (đo rồi đặt gain, không đặt dB mù): tiếng ngắn đỉnh khoảng -8 đến -15 dB, tiếng nền rms khoảng -28 đến -32 dB; tiếng hơi thở/thở dài/cười/sụt sịt đặt vào quãng lặng của lời, không đè dưới giọng. Trước khi dựng bản cuối phải rà TỪNG câu lời kể, mọi hành động có tiếng (kể cả thở dài, cười, nghẹn, khóc, chép miệng) đều phải có cue và đo lại ở đúng giây. Mẫu: `phan-tich-ngach-moi/am-thanh-bua.py` (sai sót Sao Mai 17/12: tiếng thở dài chương 2 quá nhỏ, không nghe).
- Mọi video dài (phim một tập hoặc nhiều chương) BẮT BUỘC có hook 5-6 giây ở đầu, theo 6 quy tắc hook ở trên (mẫu `phan-tich-ngach-moi/hook5.py`); Claude tự kiểm hook trước khi dựng bản cuối và trước khi đăng, thiếu hook thì không đăng (chủ kênh yêu cầu 17/12/2026).
- Truyện một tập dài (ngách phim) đăng YouTube ở chế độ bài đăng thường (video dài trong mục Videos, 16:9 hoặc dọc nhưng không gắn #shorts, tiêu đề tò mò, mô tả có danh sách chương và ghi nguồn nhạc), không đăng ở dạng Short (chủ kênh yêu cầu 17/12/2026). Short chỉ dành cho truyện nhiều tập ngắn.
- Không đổi giới hạn trong `studio.config.json` khi chủ kênh chưa yêu cầu.

Chạy `python -m unittest discover -s tests` trước khi commit.
