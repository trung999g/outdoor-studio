import json
P='stories/ben-tuong.json'
s=json.load(open(P,encoding='utf-8'))
V=[
# Bài 1
[("Căn 1307 rẻ một nửa","Chiều muộn tháng Mười Một, Hạnh kéo vali lên tầng mười ba chung cư Mây Xanh. Căn 1307 rẻ bằng nửa giá thị trường, và cô chủ nhà ký hợp đồng ngay trước cửa."),
 ("Ba điều cô Diệu dặn","Cô Diệu giơ ba ngón tay, giọng đều đều: “Sau mười giờ đêm, đừng ngân nga. Nghe ba tiếng gõ tường, đừng gõ lại.” Ánh mắt bà cứ liếc về cuối hành lang."),
 ("Cánh cửa dán giấy","“Còn điều thứ ba, đừng đáp lời giọng nào vọng từ tường bên kia.” Bà nói như đùa. Cuối hành lang, cửa 1308 dán giấy niêm phong đã ngả vàng suốt tám năm."),
 ("Đêm đầu tiên","Hạnh đặt micro, mở hai màn hình, lao vào cắt tập podcast dang dở. Cô bật cười với luật của người già rồi quên ngay."),
 ("Câu hát cũ","Mười một giờ bốn mươi, Hạnh nằm xuống, ngân nga một câu ru cũ của bà ngoại cho dễ ngủ. Cô không để ý, kim đồng hồ đã qua mười giờ từ lâu."),
 ("Câu hát từ tường","Đúng một phút sau, sau lưng đầu giường, câu hát ấy vang lên. Cùng nhịp, cùng chỗ ngập ngừng, chỉ khác là giọng lạnh và khàn hơn. Hạnh bật dậy, tim đập dồn."),
 ("Cửa 1308","Sáng hôm sau, Hạnh đi dọc hành lang đến cửa 1308. Giấy niêm phong vẫn nguyên, bụi phủ dày trước ngưỡng cửa, không một dấu giày. Căn hộ này không ai bước vào."),
 ("Bác bảo vệ ca đêm","Dưới sảnh, bác Tâm rót trà từ chiếc bình thép cũ. Nghe Hạnh hỏi về căn 1308, ông khựng tay, chỉ dặn nhỏ: “Đêm nào nghe gõ tường, cứ ngồi yên.”"),
 ("Máy ghi âm giữa phòng","Hạnh không tin chuyện tâm linh. Cô đặt máy ghi âm giữa phòng khách, hướng vào bức tường chung, quyết tìm cho ra nguồn tiếng vọng bằng số liệu như mọi khi."),
 ("Một, hai, ba","Cô đọc to: “Một, hai, ba.” Sáu mươi giây im lặng trôi qua. Rồi bức tường trắng đáp lại bằng chính giọng cô, khàn như người lâu lắm không cất tiếng."),
 ("Ba tiếng gõ","Đêm thứ tư, ba tiếng gõ vang lên sát đầu giường. Cốc, cốc, cốc. Hạnh nhớ lời dặn, nhưng nắm tay đã giơ lên, dừng lại chỉ cách bức tường một gang."),
 ("Nửa đêm cô Diệu chạy lên","Nửa đêm, Hạnh gọi cô Diệu. Bà chạy lên tầng mười ba, thấy cô đứng giữa hành lang, tay run run giơ điện thoại đang ghi âm về phía cuối dãy."),
 ("Tiếng nói trước tôi","Cô Diệu nghe đoạn ghi âm rồi lặng đi. Bà chỉ nói: “Từ nay đừng ở một mình, và tuyệt đối đừng nói theo bất cứ lời nào trong tường.”"),
 ("Sóng âm đi trước","Hạnh tua lại tệp ghi âm trên màn hình. Giọng khàn của bức tường nằm trước giọng cô đúng sáu mươi giây. Tường nói trước, còn cô chỉ là kẻ lặp lại."),
 ("Câu hỏi trong tường","Nửa đêm, ba tiếng gõ lại vang lên. Rồi chính giọng Hạnh, từ trong tường, thì thầm: “Hạnh ơi, có ai ở đó không?” Câu ấy, cô chưa hề nói."),],
# Bài 2
[("Quán cà phê buổi sáng","Sáng hôm sau, Hạnh kéo Vy xuống quán cà phê tầng trệt, đưa tai nghe cho bạn. Nghe hết đoạn ghi âm, bàn tay Vy lạnh ngắt, ly cà phê run nhẹ trên bàn."),
 ("Một phút sớm hơn","Hạnh chỉ cho Vy hai sóng âm trên điện thoại. Giọng trong tường luôn đi trước cô một phút. Vy hỏi nhỏ: “Sao nó biết cậu sắp nói gì?” Hạnh không trả lời được."),
 ("Thang máy lên mười ba","Vy năn nỉ Hạnh sang ở nhà mình, nhưng cô từ chối vì còn hợp đồng sáu tháng. Thang máy ì ạch đi lên, nút số mười ba sáng lên trong căn buồng nhỏ."),
 ("Thợ kỹ thuật","Quang, thợ kỹ thuật của tòa nhà, được gọi đến kiểm tra đường ống. Anh đo từng bước, đối chiếu bản vẽ: tường hai mươi phân, tường đặc, không có gì bất thường."),
 ("Tường rỗng","Quang gõ đốt ngón tay vào tường chỗ đầu giường. Tiếng dội đục và sâu, như có một khoang rỗng rất rộng. Lạ ở chỗ bản vẽ không ghi khoang rỗng nào cả."),
 ("Lạnh hơn tám độ","Nhiệt kế chạm tường báo thấp hơn phòng tám độ. Đèn trán Quang nhấp nháy. Anh cười gượng, và cả hai cùng nghe có ai đó đang thở, rất khẽ, sau lớp thạch cao."),
 ("Im lặng thử tường","Đêm đó Hạnh quyết thử một việc. Cô nằm im, không nói, không hát, chỉ bật máy ghi âm áp vào ngực để xem bức tường có tự lên tiếng khi không ai gợi."),
 ("Mười một giờ năm mươi chín","Mười một giờ năm mươi chín, tường thì thầm: “Mình sợ quá, mình sợ quá.” Hạnh nằm bất động, môi mím chặt, một chữ cũng chưa thốt ra khỏi miệng."),
 ("Mười hai giờ đúng","Đúng mười hai giờ, nước mắt Hạnh trào ra và cô bật thành tiếng, đúng ba chữ ấy: “Mình sợ quá.” Bức tường đã đọc được cô trước cả khi cô tự biết."),
 ("Một giờ sáng ở sảnh","Một giờ sáng, Hạnh trùm chăn xuống sảnh, mắt đỏ hoe. Bác Tâm không hỏi gì, chỉ rót cho cô tách trà nóng, rồi chậm rãi kể về người từng ở căn 1308."),
 ("Chị Lệ đọc sách nói","“Chị Lệ ba mươi lăm tuổi, đọc sách nói thuê.” Chị sống một mình, ít ra khỏi nhà. Cả tầng mười ba chỉ nghe giọng chị qua tường mỗi đêm, dịu như tiếng ru."),
 ("Tháng Bảy năm ấy","Tháng Bảy năm ấy, đêm nào chị cũng gõ tường ba tiếng rồi hỏi: “Có ai ở đó không?” Không ai đáp. Bác Tâm nhìn vào tách trà, nói thêm: “Tôi cũng không.”"),
 ("Giọng khản","Hạnh hiểu vì sao cô Diệu cấm gõ lại. Nhưng nghe tiếng hỏi ấy mỗi đêm, cô suýt đáp. Sáng nay giọng cô đã khản đi một nửa, nuốt nước bọt cũng thấy đau."),
 ("Cửa niêm phong","Hạnh nhờ Quang mở cửa 1308. Anh bóc tờ giấy niêm phong, tra chìa khóa. Vừa xoay khóa, trong căn hộ vang lên tiếng ghế kéo lê rất chậm trên nền gạch."),
 ("Vệt chân trần","Cánh cửa hé mở, mùi ẩm và gỗ cũ phả ra. Trên lớp bụi dày, một vệt chân trần chạy thẳng ra cửa, còn mới tinh, như vừa có người bước qua họ."),],
# Bài 3
[("Căn 1308","Quang bước vào căn 1308 trước, đèn trán quét qua những khối đồ phủ vải trắng. Góc trái là một góc thu âm nhỏ, bụi phủ dày như lớp tuyết đầu mùa."),
 ("Cuốn sổ lịch đọc","Trên bàn thu có cuốn sổ lịch đọc sách nói. Trang cuối ghi: “Tháng Bảy, đêm mười ba. Không ai nghe cũng được, miễn ai đó đáp lại một tiếng.” Mực đã nhòe."),
 ("Hai căn chung một tường","Hạnh sang theo. Chiếc micro cũ nằm đúng sau bức tường đầu giường nhà cô. Hai căn hộ chỉ cách nhau một lớp thạch cao, một khoang bịt kín và tám năm im lặng."),
 ("Em gái tôi","Dưới quán cà phê, cô Diệu siết chuỗi hạt, cuối cùng nói ra điều giấu tám năm: “Lệ là em gái ruột của tôi.” Hạnh và Quang ngồi lặng, không ai dám ngắt lời."),
 ("Cuộc điện thoại bị lỡ","Tháng Bảy năm ấy, Lệ gọi chị, giọng yếu lắm. Cô Diệu bận hàng ở chợ, hẹn sáng mai. Sáng mai bà đến, đứng nghe điện thoại ngoài cửa căn hộ, thì đã muộn."),
 ("Mười một ngày","Bảo vệ phá cửa. Lệ nằm yên cạnh bức tường, bàn tay còn áp vào đó. Mười một ngày không ai hay biết. Và suốt mười một đêm, cô đã gõ ba tiếng."),
 ("Tôi tưởng là chuột","Đêm thứ mười một, bác Tâm nghe tiếng gõ trên tầng nhưng nghĩ là chuột. Ông ngồi một mình ở bàn trực, nắm chặt chiếc còi, hối hận đến tận bây giờ."),
 ("Người đáp lời mất giọng","Từ đó, ai thuê căn 1307 cũng nghe Lệ hát nhẹ. Ai đáp lời, sáng ra mất giọng rồi bỏ đi. Cô Diệu đặt luật “đừng đáp”, vì bà sợ mất thêm người."),
 ("Giọng khàn là của tôi","Hạnh chợt hiểu: giọng khàn trong tường chính là giọng cô, bị lấy đi từng chút. Đêm nào cô nói, tường lấy thêm một chút. Giờ cô mở miệng chỉ còn hơi gió."),
 ("Thì thào trên giấy","Vy đến thăm, Hạnh chỉ còn thì thào. Cô viết ra giấy: “Giọng tớ đang rời đi.” Vy hỏi sao không dọn đi, Hạnh viết: “Tớ đi thì nó giữ lại giọng tớ.”"),
 ("Đĩa chưa phát","Trong tủ thu âm, Quang tìm thấy một chiếc đĩa chưa từng phát, nhãn viết tay: “Gửi người trả lời.” Anh cắm vào chiếc loa cũ, đầu ngón tay run bần bật."),
 ("Gửi người trả lời","Loa phát giọng Lệ, dịu và trong: “Nếu ai nghe được đĩa này, xin trả lời tôi. Tôi gọi suốt tám năm. Tôi không muốn lấy giọng ai, chỉ là không còn giọng mình.”"),
 ("Đèn tắt cả tầng","Đêm đó đèn hành lang tắt cả tầng. Bác Tâm cầm đèn pin chạy lên, thấy cửa 1308 mở rộng, một bóng người quay lưng đứng đó, tóc chạm sàn."),
 ("Người đàn bà quay lại","Bóng ấy quay lại. Mặt chị Lệ không đáng sợ, chỉ rất buồn. Chị giơ tay gõ vào không khí ba tiếng, trên cổ áo cài một chiếc micro bạc nhỏ."),
 ("Giọng bay đi","Cô Diệu lao tới: “Lệ ơi, chị đây!” Giọng bà bật ra rồi cạn trống. Hạnh chưa kịp ngăn. Bà ôm cổ họng, môi vẫn mấp máy mà không còn một âm nào."),],
# Bài 4
[("Giọng cô Diệu","Cô Diệu há miệng, không ra tiếng. Giọng bà vừa bay sang người đứng trước mặt. Chị Lệ ôm lấy cổ mình, hoảng hốt như vừa vô tình lấy nhầm đồ của ai."),
 ("Viết ra giấy","Cô Diệu ngồi bệt xuống sàn hành lang, viết run run vào cuốn sổ: “Em tôi đâu muốn lấy giọng ai. Tám năm nó đói tiếng người.” Hạnh ngồi xuống cạnh, đỡ vai bà."),
 ("Trang đầu của cuốn sổ","Quang lật lại cuốn sổ của Lệ dưới đèn trán. Trang đầu ghi: “Tôi gõ tường ba tiếng để báo mình còn sống. Ai gõ lại, tôi biết có người nghe.”"),
 ("Cô Diệu dặn ngược","Hạnh ngồi trước bàn làm việc, nhìn ảnh trang sổ trên điện thoại. Vậy là luật cô Diệu đã dặn ngược. Lệ chưa từng xin lời nói. Chị chỉ cần ba tiếng gõ."),
 ("Kế hoạch bốn người","Ở quán cà phê, Quang vẽ sơ đồ tầng lên khăn giấy. Bốn người chia nhau ba vị trí: Hạnh ở đầu giường, Quang trong 1308, Vy ngoài cửa. Bác Tâm gác cầu thang."),
 ("Gác cầu thang","Bác Tâm tắt camera sảnh, khóa cửa kính, lên ngồi bậc thang cuối tầng mười ba, đèn pin đặt trên đùi. Lần này, ông không nghĩ đó là chuột nữa."),
 ("Câu hỏi đến sớm","Mười một giờ năm mươi chín, Hạnh áp tay lên bức tường lạnh. Giọng khàn thì thầm trước một phút: “Có ai ở đó không?” Dưới bàn tay cô, hơi lạnh bỗng ấm lên."),
 ("Tiếng gõ thứ nhất","Hạnh nhắm mắt, gõ một tiếng lên tường. Cốc. Bên kia im bặt, như người sắp khóc. Tay cô run, sợ mất thêm giọng, nhưng không rút lại."),
 ("Tiếng gõ thứ hai","Trong căn 1308, Quang nghe tiếng gõ dội sang. Anh gõ tiếng thứ hai vào cánh tủ thu âm. Cốc. Đèn trán anh tắt phụt, chỉ còn ánh đèn đường qua cửa sổ."),
 ("Tiếng gõ thứ ba","Ngoài hành lang, Vy gõ tiếng thứ ba lên cửa 1308. Cánh cửa tự mở nhẹ. Gió lạnh thổi qua, mang mùi hoa sữa dịu, như có ai vừa đi ngang qua cô."),
 ("Ba tiếng đã đủ","Lệ đứng giữa căn hộ trống, dang tay. Ánh sáng nhạt rơi khỏi chị như bụi mịn, bay về phía cửa. Ba tiếng gõ đã đủ. Chị trả lại giọng cho từng người."),
 ("Em tôi cười","Giọng cô Diệu trở về cổ họng. Em gái bà đứng đó, gần như trong suốt. “Chị xin lỗi vì không nghe điện thoại hôm ấy.” Lệ nhìn chị, và mỉm cười."),
 ("Sáng hôm sau","Sáng hôm sau, bức tường im lặng. Giọng Hạnh vẫn khàn nhưng đã nói được. Cô Diệu mở cửa 1308, kéo hết vải trắng, cho nắng đầu tiên rọi vào sau tám năm."),
 ("Hoa trắng ở sảnh","Cuối tuần, cô Diệu đặt bó hoa trắng và thắp hương ở sảnh. Từ đó, mỗi đêm bác Tâm đều gõ nhẹ vào tường cầu thang ba tiếng rồi mới về."),
 ("Căn bên kia","Một tuần sau, có tiếng gõ từ phía căn 1306. Qua mắt thần, hành lang trống. Rồi từ tường bên kia, giọng Hạnh thì thầm: “Có ai ở đó không?” Cô chưa mở miệng."),],
]
labels=("narrator","label")
for p,vs in zip(s['posts'],V):
    assert len(p['scenes'])==len(vs)==15
    for sc,(t,v) in zip(p['scenes'],vs):
        sc['title']=t; sc['voiceover']=v
        for k in labels: sc.pop(k,None)
s['summary']="Hạnh thuê căn 1307 giá rẻ ở chung cư Mây Xanh. Bức tường chung với căn 1308 bị niêm phong bắt đầu nói lại lời cô, nhưng nói trước đúng một phút. Truyện kể như một bộ phim kinh dị ngắn, đi từ điềm nhỏ đến bí mật tám năm của hai chị em."
s['rules'][2]="Giọng trong tường luôn đi trước giọng Hạnh đúng sáu mươi giây."
s['niche']="Chuyện chung cư dàn dựng như phim (thử nghiệm)"
json.dump(s,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
