---
name: outdoor-studio-production
description: Tuyển chọn ngách từ Research Feed và biến ý tưởng của Outdoor Studio thành kịch bản, prompt ảnh, prompt video, phân cảnh và kế hoạch âm thanh có thể dựng. Dùng khi nghiên cứu nội dung, phân tích clip mẫu, cập nhật Creative Library hoặc sửa cảnh quay cho Outdoor Studio.
---

# Outdoor Studio

## Chọn nội dung có thể dựng

- Bắt đầu từ Research Feed, nguồn công khai đã thu thập và Creative Library. Loại trùng ý tưởng. Phân biệt nguồn dữ kiện, clip tham khảo cách dựng và chi tiết sáng tạo. RSS là nguồn phát hiện đề tài. Chỉ mô tả khung hình hoặc âm thanh tham chiếu đã trực tiếp kiểm tra.
- Với mỗi ý tưởng muốn phát triển, ghi một hình ảnh mở cụ thể, chủ thể và bối cảnh có thể giữ đồng nhất, chuyển động quan sát được, kết quả nhìn thấy và điểm cắt hợp lý. Ý tưởng thiếu một mắt xích được giữ ở bước nghiên cứu hoặc đổi góc kể để tạo cảnh có thể sản xuất. Đừng chọn chỉ vì tiêu đề hấp dẫn.
- Ưu tiên cách thể hiện có căn cứ. Dùng cảnh hành động khi quá trình nhìn thấy được. Nếu câu chuyện dựa vào số liệu, hồ sơ hay sự kiện quá khứ, dùng đồ họa, vật thể minh họa hoặc thẻ tư liệu có ghi nhãn. Không dựng chi tiết phỏng đoán như footage thật.
- Khi có clip mẫu, ghi mốc, cỡ cảnh, điểm nét, vị trí chủ thể, chuyển động, nhịp cắt, vị trí chữ và âm thanh đã quan sát. Dùng các mốc đó để so bản xuất và sửa đúng đoạn lệch. So đặc điểm cụ thể của từng đoạn thay vì áp một bố cục hoặc bảng màu cho cả video.

## Viết kịch bản, thiết kế ảnh và video

- Viết tiếng Việt. Mở bằng hành động, kết quả hoặc câu hỏi có hình ảnh trong khoảng ba giây đầu. Mỗi cảnh có một việc chính và một kết quả. Dùng toàn cảnh để đặt không gian, cận cảnh để đọc thao tác, và giữ hình sau tiếp xúc đủ để thấy kết quả.
- Tách `image_prompt` và `visual_prompt`. Prompt ảnh mô tả một khung gốc gồm vị trí chủ thể, bối cảnh, đạo cụ, trạng thái ban đầu, góc máy, ánh sáng và vùng lấy nét. Khi việc biến đổi khó sinh đúng, chuẩn bị thêm khung kết quả cùng trục. Prompt video mô tả từ chính khung đó theo thứ tự trước → hành động → tiếp xúc → kết quả → dừng. Ghi công cụ vào từ phía nào, vật thay đổi ra sao và máy giữ hay di chuyển thế nào. Tránh dùng zoom ảnh để thay cho chuyển động của chủ thể. Với montage, tách thành các insert có điểm vào và ra.
- Giữ các trường của Studio gồm `shot_id`, `story_beat_id`, `seconds`, `start_seconds`, `end_seconds`, `action`, `camera`, `state_before`, `state_after`, hai prompt hình, `sound_prompt`, `voiceover` và `transition`. Các trạng thái liền nhau phải khớp. Đặt điểm cắt theo động tác, hướng nhìn, hình dạng chung hoặc tiếng tiếp xúc. Khi nén thời gian thật, ghi mốc time jump. Thêm chữ tiếng Việt lúc dựng.
- Với nấu ngoài trời, giữ rừng hoặc ven suối, cùng tay thuận, hướng dao, nguyên liệu, dụng cụ và ánh sáng. Ví dụ, tay phải cầm dao và tay trái giữ bí nếu brief dùng người thuận tay phải. Dựng đủ để thấy miếng bí tách ra, hạt vào cốc, hành tỏi rơi chạm dầu rồi mới đảo, ngò nằm lại và nước chanh nhỏ vào bát. Nếu clip mẫu làm hành động theo cách khác, giữ công thức và trình tự trong kịch bản Studio.

## Âm thanh và kiểm tra thành phẩm

- Mặc định lời dẫn là Voicebox nam tiếng Việt, một profile phù hợp xuyên video. Nghe thử profile và xác nhận ngôn ngữ trước khi xuất. Nếu chưa có profile phù hợp, lưu lời ở trạng thái chờ xác minh. Chế độ không lời dùng khi brief yêu cầu. Tách lời, tiếng hiện trường và hiệu ứng. Căn tiếng vào điểm chạm hình, rồi kiểm tra phát âm và độ dài của lời từng cảnh.
- Kiểm tra đoạn chuyển động và kết quả trong bản video, gồm hướng tay, vật thể có bị biến dạng, điểm lấy nét, đạo cụ có xuất hiện đột ngột, nhịp chuyển, âm thanh và chữ. So lại các mốc clip mẫu đã xem. Sửa riêng cảnh lỗi, xem lại điểm nối rồi xuất và kiểm tra MP4. Giữ nghiên cứu và kịch bản cloud độc lập với tiến trình render hoặc Voicebox. Bản xuất vào duyệt thành phẩm trước khi đăng.
