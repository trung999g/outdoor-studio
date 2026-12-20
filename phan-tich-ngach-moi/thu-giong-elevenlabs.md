# Thử giọng ElevenLabs cho "Căn hộ bên cạnh vọng lại lời tôi sau một phút"

Studio không tạo giọng nói. Tài liệu này để chủ kênh tự thử trên ElevenLabs. Tôi chưa kiểm tra danh sách giọng hiện có của tài khoản, nên chỉ mô tả **kiểu giọng cần tìm**; hãy lọc trong thư viện giọng theo ngôn ngữ Vietnamese, giới tính, độ tuổi, rồi nghe thử bằng đoạn mẫu bên dưới.

## 1. Phân tích giọng từng vai

| Vai | Kiểu giọng cần tìm | Tốc độ | Ổn định (Stability) | Phong cách (Style) | Ghi chú diễn |
|---|---|---|---|---|---|
| **Người dẫn truyện** | Nam hoặc nữ, trầm, ấm, đều như phim tài liệu kinh dị; miền Nam hoặc giọng chuẩn dễ nghe | 0.9-0.95 | Cao (khoảng 55-70%) | Thấp (0-15%) | Ngắt nhịp rõ sau mỗi câu; hạ giọng ở câu cuối cảnh |
| **Hạnh** | Nữ 27-30, trầm ấm, có hơi thở | 0.95 | Trung bình (40-50%) | Thấp-trung | Chương 1 tỉnh táo; về sau khàn, nhỏ dần |
| **Cô Diệu** | Nữ 58-65, chậm, hơi cứng, giọng người buôn bán | 0.85-0.9 | Cao | Thấp | Nghẹn ở câu thú nhận |
| **Bác Tâm** | Nam 55-60, khàn nhẹ | 0.85 | Trung bình-cao | Thấp | Hay ngừng giữa câu như người nhớ lại |
| **Quang** | Nam 32-36, nhanh, thực tế | 1.0-1.05 | Trung bình | Trung bình | Hay nói số đo; sợ thì cười gượng |
| **Vy** | Nữ 25-28, sáng, nói nhanh | 1.0-1.05 | Thấp-trung (35-45%) | Trung bình | Nhỏ và run khi sợ |
| **Lệ** | Nữ 33-37, giọng đọc sách nói, tròn vành chữ | 0.85-0.9 | Cao | Thấp | Thêm hồi âm nhẹ (reverb) khi dựng; không dọa, chỉ buồn |

Các giá trị trên là điểm xuất phát, cần nghe và chỉnh. Gợi ý quy trình:
1. Chọn model đa ngôn ngữ mới nhất có hỗ trợ tiếng Việt (Multilingual v2 hoặc v3 nếu tài khoản có). Kiểm tra mục ngôn ngữ trong ứng dụng trước khi chọn.
2. Mỗi vai một giọng riêng, ghi lại Voice ID.
3. Với dấu thanh tiếng Việt, đọc thử vài câu có từ khó ("khoang rỗng", "niêm phong", "thạch cao") và sửa chính tả/viết lại nếu đọc sai.
4. Số đọc thành chữ ("mười ba", "một nghìn ba trăm linh bảy") để tránh đọc sai.
5. Nếu dùng v3, có thể dùng thẻ cảm xúc dạng `[whispers]`, `[sighs]`; kiểm tra tài liệu của họ vì thẻ thay đổi theo phiên bản. Các chú thích trong ngoặc vuông ở đoạn mẫu bên dưới là gợi ý diễn: **xóa trước khi dán** nếu dùng model không hỗ trợ thẻ.

Hiệu ứng làm ở khâu dựng, không làm bằng giọng đọc:
- **Giọng trong tường:** dùng lại giọng Hạnh, hạ thấp một nửa cung, thêm khàn, đặt trước giọng Hạnh sáu mươi giây.
- **Tiếng gõ:** ba tiếng đều nhau, mỗi người một vật (tường, cánh tủ, cánh cửa).

## 2. Lời thoại thử nghiệm dài (khoảng 2 phút)

Cách dùng: dán từng đoạn của từng vai vào đúng giọng của vai đó, rồi ghép lại. Hoặc dán riêng từng đoạn **A, B, C...** để so sánh.

**A. Người dẫn truyện (mở đầu)**

Chiều muộn tháng Mười Một, trời phùn mưa. Hạnh kéo chiếc vali lên tầng mười ba của chung cư Mây Xanh. Căn một ba không bảy cho thuê rẻ bằng nửa giá thị trường, và cô chủ nhà đã ký hợp đồng ngay trước cửa, như thể sợ cô đổi ý.

**B. Cô Diệu dặn ba điều**

“Cô gái nghe cho kỹ. Điều thứ nhất, sau mười giờ đêm, đừng ngân nga. Điều thứ hai, nghe ba tiếng gõ tường, đừng gõ lại. Còn điều thứ ba... đừng bao giờ đáp lời giọng nào vọng ra từ bức tường bên kia.”

**C. Hạnh, đêm đầu tiên**

“Luật của người già thôi mà. Mình làm âm thanh mười năm rồi, tiếng vọng nào mà chẳng giải thích được.” [cười khẽ, rồi nhỏ dần] “Nhưng sao câu hát đó... lại phát ra từ bên kia tường nhỉ?”

**D. Người dẫn truyện (cú dọa)**

Một phút sau, đúng một phút, từ sau lưng đầu giường, câu hát ấy vang lên. Cùng nhịp, cùng chỗ ngập ngừng, chỉ khác là giọng lạnh và khàn hơn. Hạnh ngồi bật dậy. Ngoài kia, thành phố vẫn sáng đèn, nhưng trong phòng chỉ còn tiếng tim cô đập.

**E. Bác Tâm kể về Lệ**

“Chị Lệ ấy mà... ba mươi lăm tuổi, đọc sách nói thuê. Sống một mình. Đêm nào chị cũng gõ tường ba tiếng, rồi hỏi: có ai ở đó không? [ngừng] Không ai trả lời. Tôi cũng không. Tôi cứ tưởng là chuột.”

**F. Quang đo tường**

“Tường hai mươi phân, bản vẽ ghi là tường đặc. Nhưng nghe này... đục. Dưới tám độ so với phòng này. [cười gượng] Chắc là... đường ống thôi. Chắc vậy.”

**G. Vy**

“Hạnh, cậu dọn sang nhà tớ đi! Giọng cậu... sao khàn thế này? [nhỏ, run] Tớ sợ lắm, nhưng tớ không bỏ cậu đâu.”

**H. Lệ, đĩa "Gửi người trả lời"**

“Nếu có ai nghe được đĩa này, xin hãy trả lời tôi. Tôi đã gọi suốt tám năm. Tôi không muốn lấy giọng của ai cả. Tôi chỉ... không còn giọng của mình nữa.”

**I. Cô Diệu thú nhận**

“Lệ là em gái ruột của tôi. Hôm đó nó gọi, giọng yếu lắm. Tôi bận hàng ở chợ, tôi hẹn sáng mai. [nghẹn] Sáng mai tôi đến... thì đã muộn.”

**J. Người dẫn truyện (kết)**

Ba tiếng gõ vang lên, ở ba chỗ khác nhau. Một trên tường đầu giường. Một trên cánh tủ thu âm. Một trên cánh cửa một ba không tám. Và trong căn hộ trống, Lệ dang tay, mỉm cười, trả lại giọng cho từng người. Một tuần sau, từ căn một ba không sáu, có tiếng gõ khẽ. Giọng Hạnh thì thầm: có ai ở đó không? Cô chưa hề mở miệng.

## 3. Danh sách nghe thử

- Hai giọng nữ (Hạnh và Vy) có phân biệt được không khi nghe ngắn?
- Cô Diệu và Lệ có khác hẳn nhau không (một già cứng, một dịu sách nói)?
- Người dẫn và bác Tâm có bị trùng không?
- Dấu thanh có đọc đúng ở các từ: "khoang rỗng", "niêm phong", "thạch cao", "ngân nga"?
- Nhịp ngắt giữa câu có đủ để thành phim, không bị đọc dồn?

## 4. Các loại giọng tiếng Việt trên ElevenLabs (cách chọn)

Nguồn: [danh sách ngôn ngữ](https://elevenlabs.io/docs/help-center/other/what-languages-do-you-support), [trang tiếng Việt](https://elevenlabs.io/text-to-speech/vietnamese), [thông báo hỗ trợ tiếng Việt](https://elevenlabs.io/blog/introducing-vietnamese-norwegian-and-hungarian). Các nguồn không hoàn toàn thống nhất về model nào hỗ trợ tiếng Việt; hãy xem trang model trong tài khoản trước khi chọn.

| Loại giọng | Ưu | Nhược | Dùng cho vai |
|---|---|---|---|
| **Giọng thư viện bản ngữ Việt** (lọc ngôn ngữ Vietnamese, ưu tiên giọng có accent Việt) | Dấu thanh, nhịp câu tự nhiên nhất | Số lượng và độ phủ giọng Bắc/Trung/Nam chưa kiểm tra; giọng cộng đồng có thể bị gỡ | Người dẫn truyện, Hạnh, bác Tâm, cô Diệu |
| **Giọng đa ngôn ngữ có sẵn** (giọng tiếng Anh đọc tiếng Việt) | Chất giọng đẹp, ổn định | Dễ lệch dấu và có giọng nước ngoài | Chỉ thử nhanh, không dùng bản chính |
| **Giọng nhân bản** (từ bản ghi tiếng Việt của người thật, cần có sự đồng ý của chính chủ) | Giữ đúng vùng miền và tuổi | Cần mẫu sạch; không dùng giọng người khác khi chưa được phép | Giọng trong tường (từ chính giọng Hạnh) |
| **Giọng tự thiết kế bằng mô tả** (Voice Design) | Tạo giọng già, khàn, giọng sách nói theo ý | Kết quả khó đoán, nên tạo vài bản rồi chọn | Cô Diệu, Lệ, bác Tâm |

**Từ 19/12/2026 người kể luôn là "Bin - Playful, Friendly & Expressive"**, không chọn lại; quy tắc dưới đây chỉ còn áp dụng cho các vai khác.

Quy tắc chọn: người dẫn truyện chọn bản ngữ ổn định cao nhất; vai già và vai ma ưu tiên giọng thiết kế rồi nghe thử đoạn H và I trong mục 2; mọi giọng cần đọc đúng bốn từ khó ở danh sách nghe thử trước khi chốt.
