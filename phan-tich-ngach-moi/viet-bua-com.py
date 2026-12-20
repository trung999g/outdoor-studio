"""Ghi stories/bua-com-chieu.json (phim chung cư số 2: bà Tư đói, bát cơm lúc 12 giờ 10). Chạy: python phan-tich-ngach-moi/viet-bua-com.py"""
import json

P = {"id": "phuong", "name": "Phương", "age": 28, "role": "Nhân vật chính, kế toán, vừa mua căn 904 chung cư Sao Mai",
     "que_quan": "Nam Định, miền Bắc",
     "face": "soft round face, bright dark-brown eyes with a gentle upward curve, a small dimple on the right cheek, thin arched eyebrows, a small rounded nose",
     "hair": "long straight black hair tied in a low ponytail with a few loose strands at the temples",
     "outfit": "a cream knit cardigan over a white blouse, light grey trousers, a thin lanyard office pass tucked into the pocket",
     "signature_prop": "a small round silver wristwatch with a brown leather strap",
     "voice": "Nữ miền Bắc (Nam Định), 26-30 tuổi, giọng sáng, nhịp nhanh, càng sợ càng nhỏ giọng"}
S = {"id": "sau", "name": "Bà Sáu", "age": 68, "role": "Hàng xóm căn 905, ở tòa nhà từ ngày đầu",
     "que_quan": "Bến Tre, miền Nam",
     "face": "round tanned face with soft deep wrinkles, small warm brown eyes, high cheekbones, a faint mole beside the nose",
     "hair": "short grey permed hair pinned back with a black clip",
     "outfit": "a faded floral short-sleeved blouse, dark brown loose trousers, rubber sandals",
     "signature_prop": "a jade bead bracelet on the left wrist",
     "voice": "Nữ miền Nam (Bến Tre), 65-70 tuổi, giọng chậm, ấm, hay kéo dài cuối câu"}
H = {"id": "hai", "name": "Chú Hải", "age": 52, "role": "Quản lý tòa nhà Sao Mai, mười lăm năm",
     "que_quan": "Cần Thơ, miền Nam",
     "face": "broad weathered face, heavy eyelids, a thick short black moustache, a deep line between the eyebrows, a small scar on the chin",
     "hair": "short black hair thinning at the crown",
     "outfit": "a light blue short-sleeved shirt with a building management badge, dark trousers, worn leather shoes",
     "signature_prop": "a heavy ring of brass keys clipped to the belt",
     "voice": "Nam miền Nam (Cần Thơ), 50-55 tuổi, giọng trầm, hay thở dài, ngập ngừng khi nói điều khó nói"}
K = {"id": "khanh", "name": "Khánh", "age": 30, "role": "Đồng nghiệp của Phương, kỹ thuật viên IT",
     "que_quan": "Hà Nội, miền Bắc",
     "face": "long narrow face, calm dark eyes behind thin-framed round glasses, a straight nose, a slight easy smile",
     "hair": "short neat black hair with a small side parting",
     "outfit": "a charcoal grey polo shirt, dark jeans, white canvas sneakers, a black backpack over one shoulder",
     "signature_prop": "a small screwdriver set rolled in a canvas pouch",
     "voice": "Nam miền Bắc (Hà Nội), 28-32 tuổi, giọng nhẹ, thanh, hay đùa cho đỡ căng"}
T = {"id": "tu", "name": "Bà Tư", "age": 72, "role": "Cụ bà ở căn 904 từ ngày tòa nhà mở, đã mất, vẫn ngồi ăn trưa lúc 12 giờ 10",
     "que_quan": "Cần Thơ, miền Nam",
     "face": "thin gentle face with fine deep wrinkles, soft sunken dark eyes full of patience, a small straight nose, thin pale lips",
     "hair": "silver grey hair pulled back into a small neat bun",
     "outfit": "a white linen ao ba ba blouse with cloth buttons, loose black silk trousers, bare feet",
     "signature_prop": "a pair of old wooden chopsticks held in the right hand",
     "voice": "Nữ miền Nam (Cần Thơ), 70-75 tuổi, giọng rất nhỏ, chậm, như thở"}
U = {"id": "tuan", "name": "Tuấn", "age": 44, "role": "Con trai bà Tư, sống ở Sydney mười lăm năm",
     "que_quan": "Cần Thơ, miền Nam",
     "face": "square face with tired eyes and faint stubble, a prominent jaw, dark brows drawn together with worry, a small scar through the right eyebrow",
     "hair": "short black hair with the first grey at the temples",
     "outfit": "a navy zip-up work jacket over a grey t-shirt, a company ID card on a lanyard",
     "signature_prop": "a smartphone held in the right hand with a cracked corner",
     "voice": "Nam miền Nam (Cần Thơ), 42-46 tuổi, giọng khàn nhẹ, tiếng Việt lơ lớ vì xa nhà lâu, nghẹn khi nhắc mẹ"}

LOC = [
    {"id": "can904", "name": "Phòng khách căn 904", "look": "a small Vietnamese apartment living and dining room, an old dark wooden dining table with four chairs under a window with sheer curtains, soft daylight on the table, a modest sofa, a wall clock showing ten past twelve, a bright airy but slightly lonely look"},
    {"id": "bepnha", "name": "Bếp căn 904", "look": "a narrow modern kitchen of a small apartment, a gas stove with a clay pot on it, a window above the sink, a rice cooker on the counter, white tiles, warm yellow ceiling light"},
    {"id": "hanhlang", "name": "Hành lang tầng 9", "look": "an outdoor-style apartment corridor on the ninth floor of an old Saigon building, doors 904 and 905 side by side, a concrete railing with the city behind, dim yellow lamps, some potted plants outside the doors"},
    {"id": "sanhquanly", "name": "Sảnh và bàn quản lý", "look": "the ground floor lobby of an old apartment building with a small management desk, a wall of metal mailboxes, a ceiling fan, a thermos and a tea cup on the desk, tiled floor reflecting the lights"},
    {"id": "can905", "name": "Phòng khách căn 905", "look": "a cosy cluttered apartment living room, an altar shelf with a small incense bowl and framed photos, a tea set on a low table, flowered curtains, a pot of orchids at the window"},
    {"id": "phongngu", "name": "Phòng ngủ căn 904", "look": "a small bedroom with a single bed, a bedside lamp, the door slightly open to the dark living room, soft night light from a window"},
    {"id": "sydney", "name": "Căn hộ của Tuấn ở Sydney", "look": "a small modern flat at night in Sydney, a laptop open on a table, a window showing city lights and a harbour bridge far away, neutral cool light with one warm lamp"},
    {"id": "canhoxua", "name": "Căn 904 ngày xưa", "look": "the same apartment living room many years ago, the old dark wooden table, a faded calendar on the wall, simple furniture, a single bowl of rice and a plate of braised fish on the table, quiet and aged"},
]

# (tiêu đề, lời kể, camera, hành động, nhân vật, bối cảnh, tông màu, chuyển động)
CH = []
CH.append(("Bài 1: Bát cơm thứ hai", "Có người ăn cơm trong nhà tôi lúc không ai ở nhà",
 "Phương mới mua căn 904 và lắp camera. Trưa nào, bát cơm cũng tự xuất hiện trên bàn. Hàng xóm nói căn hộ này có người ăn trước cô.",
 [
 ("Căn hộ đầu tiên", "Phương mua căn 904 chung cư Sao Mai bằng tiền dành dụm sáu năm. Cô đứng giữa phòng khách trống, cười một mình, thấy mình cuối cùng cũng có nhà.", "Medium shot from the doorway", "Phuong stands in the middle of the empty living room smiling, holding a ring of keys, the old wooden table in the background", ["phuong"], "can904", "am-ap", ""),
 ("Chiếc bàn gỗ cũ", "Chú Hải quản lý đưa chìa khóa, dặn qua loa: chủ cũ để lại chiếc bàn gỗ, cô cứ dùng. Ông tránh nhìn vào góc bếp rồi vội đi xuống.", "Medium two-shot in the corridor", "Chu Hai hands the keys to Phuong in front of door 904 while looking away toward the kitchen window side", ["phuong", "hai"], "hanhlang", "dem", ""),
 ("Đĩa bánh của bà Sáu", "Bà Sáu hàng xóm mang sang đĩa bánh. Bà nhìn quanh nhà rất lâu rồi dặn: con ở một mình hả, trưa trưa nhớ đóng cửa sổ bếp nghe con.", "Medium shot", "Ba Sau holds out a plate of cakes at the doorway and looks past Phuong into the flat with a worried face", ["phuong", "sau"], "can904", "dem", ""),
 ("Bữa đầu tiên", "Phương nấu bữa đầu tiên: cá kho tộ, canh chua, nồi cơm nóng. Cô ăn một mình bên chiếc bàn gỗ cũ, tự nhủ từ nay bữa nào cũng phải tử tế.", "Medium shot across the table", "Phuong sits alone at the old wooden table with a bowl of rice, braised fish and sour soup in front of her, eating with a content smile", ["phuong"], "can904", "am-ap", ""),
 ("Lắp camera", "Căn hộ sát cầu thang bộ nên cô lắp một chiếc camera nhỏ ở phòng khách cho yên tâm. Sáng đi làm, cô khóa cửa hai vòng, còn quay lại nhìn một lần nữa.", "Close shot on the shelf", "Phuong places a small white indoor camera on a bookshelf facing the dining table and checks the app on her phone", ["phuong"], "can904", "dem", "The tiny red light on the camera blinks once as the lens turns toward the table"),
 ("Thông báo giữa trưa", "Giữa trưa điện thoại rung báo có chuyển động. Phương mở ra xem: phòng khách vẫn trống, chỉ có nắng đổ lên chiếc bàn gỗ và hai chiếc ghế đã lùi ra.", "Close shot over her shoulder at the phone", "Phuong at her office desk looks at a phone screen showing the empty living room and the table with two chairs pulled back", ["phuong"], "can904", "dem", ""),
 ("Bát cơm vơi một nửa", "Tối về, cô thấy trên bàn một bát cơm trắng vơi một nửa, đôi đũa đặt ngay ngắn. Cô nhớ rất rõ sáng nay mình không hề dọn bát nào ra bàn.", "Close shot of the table", "Phuong stands frozen at the dining table staring at a half-eaten bowl of white rice with a pair of chopsticks laid across it", ["phuong"], "can904", "am-phu", "A thin curl of steam rises from the bowl even though nobody is home"),
 ("Hình nhòe bảy phút", "Cô tua lại video buổi trưa. Đúng mười hai giờ mười, hình ảnh nhòe đi suốt bảy phút. Khi rõ lại, bát cơm đã nằm ngay đó.", "Over the shoulder at the laptop", "Phuong at the kitchen counter with a laptop showing a blurred smear in the video timeline at 12:10, her face pale", ["phuong"], "bepnha", "dem", ""),
 ("Úp hết bát đĩa", "Cô cho là mình mệt nên nhớ nhầm. Hôm sau cô úp hết bát đĩa vào kệ, khóa tủ bếp, rồi để camera ghi suốt buổi trưa.", "Medium shot", "Phuong locks the kitchen cabinet with a small padlock after stacking all bowls and plates inside", ["phuong"], "bepnha", "dem", ""),
 ("Mười hai giờ mười", "Mười hai giờ mười, hình lại nhòe. Khi rõ lại, bát cơm đã trên bàn, hơi nóng vẫn còn bốc lên mỏng như khói hương.", "Wide shot from the camera's view", "The empty dining table seen from the shelf camera with a fresh bowl of rice that has just appeared, thin steam above it, the chairs slightly pulled back", ["phuong"], "can904", "am-phu", "The steam above the bowl drifts and one chair scrapes back a little"),
 ("Cuộc gọi cho Khánh", "Phương gọi cho Khánh, đồng nghiệp làm kỹ thuật, giọng Hà Nội nhẹ tênh. Anh cười: máy rẻ tiền thôi, cuối tuần tớ qua xem cho.", "Medium shot split between two people", "Phuong on the phone in the office corridor while Khanh laughs and holds his own phone at his desk in the background", ["phuong", "khanh"], "sanhquanly", "am-ap", ""),
 ("Bát cơm cho người lạ", "Tối đó cô đặt một bát cơm lên bàn, kê đũa ngay ngắn, rồi vào phòng ngủ. Nửa đêm, cô nghe tiếng đũa chạm bát rất khẽ ngoài phòng khách.", "Close shot toward the door gap", "Phuong lies awake in bed turned toward the slightly open bedroom door, listening, the dark living room beyond", ["phuong"], "phongngu", "dem", ""),
 ("Chiếc ghế lùi ra", "Cô mở hé cửa. Trong ánh đèn đường, chiếc ghế đầu bàn đang lùi ra sau như có ai vừa đứng dậy. Bát cơm trống trơn.", "Medium shot through the doorway", "Phuong peeks through the gap of the bedroom door at the dining table where one chair is pulled back and an empty bowl sits clean", ["phuong"], "phongngu", "am-phu", "The pulled-back chair slides slowly back under the table with a soft scrape"),
 ("Gõ cửa bà Sáu", "Sáng hôm sau Phương gõ cửa bà Sáu. Bà nhìn cô một lúc lâu, rồi nói chậm rãi: bà Tư ở căn con, bả ăn trưa lúc mười hai giờ mười.", "Medium two-shot", "Ba Sau opens the door of 905 and looks at Phuong gravely while Phuong holds her phone with the blurred footage", ["phuong", "sau"], "can905", "dem", ""),
 ("Đừng ăn trước bả", "Bà Sáu khẽ dặn: con đừng ăn trước bả, đừng nói chuyện với bả, bả đói lâu lắm rồi. Phương đứng chết lặng ngoài hành lang.", "Close shot", "Ba Sau squeezes Phuong's wrist with her jade bracelet visible while Phuong stares at door 904 down the corridor", ["phuong", "sau"], "hanhlang", "am-phu", ""),
 ]))
CH.append(("Bài 2: Bà Tư đói", "Bà Tư đói, mỗi ngày một nhiều hơn",
 "Chú Hải kể chuyện mười lăm năm trước. Phương càng cho bà ăn thì bà càng đói. Khánh ghi được tiếng thì thầm trong căn hộ.",
 [
 ("Chú Hải kể", "Phương xuống hỏi chú Hải. Ông thở dài: mười lăm năm trước bà Tư ở một mình căn 904, con trai đi Úc không về, bà mất chín ngày mới có người hay.", "Medium shot across the management desk", "Chu Hai sits behind the lobby desk with a tea cup, speaking heavily while Phuong listens standing in front of him", ["phuong", "hai"], "sanhquanly", "dem", ""),
 ("Chín ngày", "Chú Hải nói thêm: người ta tìm thấy bà ngồi bên bàn, trước mặt còn bát cơm đã nguội. Người thuê nào về sau cũng dọn đi vì bát cơm ấy.", "Close shot", "Chu Hai stares into his tea cup, his hand trembling slightly, the building keys on his belt", ["hai"], "sanhquanly", "hoi-tuong", ""),
 ("Bàn ăn ngày xưa", "Ngày ấy bà Tư nấu cá kho mỗi trưa, nhưng không ai ăn cùng. Bà ngồi đúng chỗ ấy, đợi một tiếng gọi má từ đầu dây bên kia.", "Wide shot", "Ba Tu, a thin old woman, sits alone at the same wooden table in the old apartment with a bowl of rice and braised fish, looking at an old phone", ["tu"], "canhoxua", "hoi-tuong", "The old phone on the table never rings and the steam from the fish slowly thins"),
 ("Thử cho bà ăn", "Phương nấu một mâm cơm đầy đủ rồi đặt lên bàn lúc mười một giờ rưỡi, cố nghĩ rằng bà chỉ cần được ăn thật no.", "Medium shot", "Phuong sets a full tray of rice, fish, vegetables and soup on the dining table in the bright morning light", ["phuong"], "can904", "am-ap", ""),
 ("Mười hai giờ hai mươi", "Trưa đó hình nhòe lâu hơn hôm trước. Mười hai giờ hai mươi, mâm cơm sạch trơn, chiếc ghế vẫn lùi ra. Bà ăn mà không hề no.", "Wide shot from the camera's view", "The shelf camera view of the table with every dish empty and one chair pulled back, a faint pale blur lingering at the chair", ["phuong"], "can904", "am-phu", ""),
 ("Khánh đến kiểm tra", "Cuối tuần Khánh đến, vác theo bộ đồ nghề. Anh cười: nếu là ma thì cũng có đuôi mạng, để tớ xem nó nhòe kiểu gì.", "Medium two-shot", "Khanh crouches by the shelf and checks the camera with a screwdriver while Phuong holds the laptop beside him", ["phuong", "khanh"], "can904", "am-ap", ""),
 ("Tiếng thì thầm", "Khánh lọc âm thanh đoạn nhòe và nghe thấy tiếng đũa chạm bát. Rồi một giọng nhỏ như hơi thở hỏi: con ăn cơm chưa?", "Close shot on two faces", "Khanh and Phuong lean over the laptop wearing earphones, Khanh's smile slowly fading as the waveform shows a faint voice", ["phuong", "khanh"], "can904", "dem", ""),
 ("Gọi tên nó", "Giọng ấy không hỏi Phương mà hỏi một người khác: Tuấn ơi, con ăn cơm chưa? Phương bỗng hiểu bà không đói cơm.", "Over the shoulder at the screen", "Phuong with a hand over her mouth in front of the paused audio waveform, tears rising in her eyes", ["phuong"], "can904", "dem", ""),
 ("Mỗi ngày một lâu", "Nhưng cô còn chưa hiểu hết. Mỗi bữa cô ăn, bà Tư lại ăn thêm. Hình nhòe từ bảy phút lên mười lăm phút rồi bốn mươi phút.", "Medium shot", "Phuong in the kitchen reading a notebook of times while a pot boils behind her, the timer on her phone showing 40 minutes", ["phuong"], "bepnha", "dem", ""),
 ("Đừng ăn nữa", "Khánh nhìn bảng ghi giờ rồi nói nghiêm túc: có vẻ mỗi lần cậu ăn ngay trong nhà, bà lại đói thêm. Cậu đang cho bà mượn cái đói của mình.", "Close shot", "Khanh pushes his glasses up while explaining seriously, a notebook with times on the table between him and Phuong", ["khanh", "phuong"], "bepnha", "dem", ""),
 ("Cô gầy đi", "Một tuần sau, Phương sụt hẳn ba cân. Cô ăn gì cũng thấy nhạt, nhìn bát cơm là buồn nôn, như có ai ăn thay mình từ bên trong.", "Medium shot", "Phuong looks pale and thin at the dining table pushing away a bowl, dark circles under her eyes", ["phuong"], "can904", "dem", "Phuong's reflection in the dark window shows the pale outline of an old woman sitting in the chair behind her"),
 ("Bà Sáu hiểu", "Bà Sáu sang thăm, thấy cô tái xanh, bà chép miệng: nó lấy đói của con rồi. Phải cho bả thấy có người ngồi ăn cùng thật sự.", "Medium two-shot", "Ba Sau holds Phuong's hands across the living room table while looking at the empty chair beside them", ["phuong", "sau"], "can904", "dem", ""),
 ("Chiếc ghế đối diện", "Phương ngồi đối diện chiếc ghế trống và thử nói khẽ. Bát cơm trước mặt bà bỗng nóng lên, như có ai đang ngồi nghe.", "Close shot", "Phuong sits across from the empty chair with a bowl of rice laid for the other seat, steam gently rising", ["phuong"], "can904", "am-phu", ""),
 ("Thì thầm lúc nửa đêm", "Đêm đó, tiếng thì thầm vang bên giường cô: má nhớ con quá, Tuấn à. Phương nằm im, nước mắt chảy dài xuống gối.", "Close shot", "Phuong lies in bed with tears on her cheeks as a pale silhouette of Ba Tu sits at the edge of the bed with her head bowed", ["phuong", "tu"], "phongngu", "am-phu", ""),
 ("Tên người con", "Sáng hôm sau, Phương hỏi chú Hải về con trai bà Tư. Ông ngập ngừng rồi lấy ra một tờ giấy ố vàng, có địa chỉ ở Sydney.", "Close shot", "Chu Hai slides a yellowed paper with a blurred address across the lobby desk to Phuong", ["phuong", "hai"], "sanhquanly", "dem", ""),
 ]))
CH.append(("Bài 3: Người con ở xa", "Người con ở xa không biết mẹ đã mất",
 "Phương tìm ra Tuấn ở Sydney. Anh không hề biết mẹ đã mất, và đã nhờ chú Hải giữ căn nhà mười lăm năm.",
 [
 ("Tìm Tuấn", "Phương và Khánh tìm ra tài khoản mạng xã hội của Tuấn nhờ địa chỉ trên tờ giấy. Anh đang ở Sydney, ảnh đại diện là một người đàn ông đứng cạnh biển.", "Over the shoulder at the laptop", "Phuong and Khanh look at a laptop showing a blurry profile photo of a man by the sea", ["phuong", "khanh"], "can904", "dem", ""),
 ("Tin nhắn đầu tiên", "Phương viết: chào anh, em đang ở căn 904 của mẹ anh. Mẹ anh nhờ em nhắn: Tuấn ơi, con ăn cơm chưa? Tin nhắn hiện đã xem.", "Close shot of the phone screen", "Phuong's thumb hovering over send on a message, the screen glowing against her face in the dark living room", ["phuong"], "can904", "dem", ""),
 ("Đêm Sydney", "Ở Sydney, Tuấn ngồi lặng trước màn hình. Anh run tay gõ trả lời: mẹ tôi chưa mất, bà vẫn đang chờ tôi ở nhà, đúng không?", "Medium shot", "Tuan sits at his laptop in the dim Sydney flat with a hand over his mouth, the screen glowing", ["tuan"], "sydney", "dem", ""),
 ("Anh không biết", "Phương gọi video. Tuấn kể anh nhờ chú Hải giữ căn nhà và gửi tiền mỗi năm, đinh ninh mẹ vẫn ở đó. Anh chưa bao giờ về.", "Medium shot of two screens", "Phuong holds her phone with Tuan's face on a video call, Tuan looking stunned and ashamed", ["phuong", "tuan"], "can904", "dem", ""),
 ("Ông Hải thú nhận", "Phương xuống sảnh chất vấn. Chú Hải cúi gằm: tôi sợ nói ra anh Tuấn sẽ bán nhà. Tôi cứ nhận tiền anh ấy gửi, cứ nói bà khỏe.", "Medium two-shot", "Chu Hai bows his head confessing in the lobby while Phuong stands with her arms crossed, hurt and angry", ["phuong", "hai"], "sanhquanly", "dem", ""),
 ("Mười lăm năm im lặng", "Phương không cãi nữa. Cô chỉ nói nhỏ: mười lăm năm bà ngồi ăn một mình, chú biết, mà chú không nói với ai một lời.", "Close shot", "Phuong looks at Chu Hai with wet eyes, controlling her voice, the lobby fan turning slowly behind her", ["phuong"], "sanhquanly", "dem", ""),
 ("Ngày Tuấn đi", "Tuấn kể lại ngày anh đi: mẹ gói cho anh hộp cơm cá kho ra sân bay, dặn xong việc ở bên kia thì về ăn với má một bữa.", "Wide shot", "Young Tuan with a backpack hugs his mother Ba Tu in the old apartment doorway, she holds a lunchbox out to him", ["tuan", "tu"], "canhoxua", "hoi-tuong", ""),
 ("Không còn kịp", "Anh nói tiếp, giọng nghẹn: tôi hứa về, nhưng đời cứ cuốn đi. Tôi tưởng mình còn nhiều thời gian lắm.", "Close shot", "Tuan on the video call wiping his eyes, the tiny harbour lights blurred behind him", ["tuan"], "sydney", "dem", ""),
 ("Anh mua vé", "Tuấn quyết định mua vé bay về Sài Gòn ngay trong đêm. Phương mỉm cười qua nước mắt: anh đến kịp bữa trưa mười hai giờ mười ngày mai.", "Medium shot", "Tuan buys a plane ticket on his laptop while Phuong on the phone screen nods through tears", ["tuan", "phuong"], "sydney", "dem", ""),
 ("Mâm cơm cho khách", "Phương và bà Sáu cùng nấu mâm cơm: cá kho tộ, canh chua, dưa cải, đúng như món bà Tư nấu ngày xưa. Căn bếp thơm cả tầng.", "Medium shot", "Phuong and Ba Sau cook together side by side in the kitchen, a clay pot of braised fish bubbling", ["phuong", "sau"], "bepnha", "am-ap", ""),
 ("Khánh dọn bàn", "Khánh lau bàn gỗ thật kỹ, kê năm chiếc ghế và một bát đũa riêng cho bà Tư ở đầu bàn, như ngày bà còn ngồi đó.", "Medium shot", "Khanh wipes the old wooden table and places five chairs with an extra bowl and chopsticks at the head of the table", ["khanh"], "can904", "am-ap", ""),
 ("Sáng hôm ấy", "Nhưng sáng hôm đó, trời bỗng tối sầm. Cả tầng mất điện, thang máy dừng lại. Chú Hải nhìn lên hành lang và tái mặt.", "Wide shot", "The ninth floor corridor goes dark with only emergency light, Chu Hai holds a flashlight and looks toward door 904", ["hai"], "hanhlang", "am-phu", "The corridor lamps flicker off one by one toward door 904"),
 ("Cửa 904 mở ra", "Cánh cửa 904 tự mở. Bà Tư đứng ở ngưỡng, tóc bạc búi gọn, chân trần, nhìn mọi người không chớp mắt.", "Wide shot", "Ba Tu stands in the open doorway of 904, pale and barefoot, her bun neatly tied, looking quietly at the group", ["tu", "phuong", "hai"], "hanhlang", "am-phu", "The doorway light flickers as Ba Tu raises one thin hand"),
 ("Bà không giận", "Bà chỉ khẽ nghiêng đầu như hỏi. Ánh mắt bà không giận, chỉ rất đói và rất mệt, như người chờ ai đó quá lâu.", "Close shot", "Ba Tu's gentle sunken eyes looking straight ahead with tired patience, pale blue light on one side of her face", ["tu"], "hanhlang", "am-phu", ""),
 ("Còn năm phút", "Chiếc đồng hồ đeo tay của Phương chỉ mười hai giờ năm phút. Còn năm phút nữa, và Tuấn vẫn chưa đến.", "Close shot", "Phuong's silver wristwatch with a brown strap showing five past twelve while she looks anxiously toward the stairs", ["phuong"], "hanhlang", "dem", ""),
 ]))
CH.append(("Bài 4: Bữa cơm mười hai giờ mười", "Bữa cơm đoàn viên lúc mười hai giờ mười",
 "Tuấn kịp về. Cả nhà cùng ngồi vào bàn. Nhưng bát cơm không dành cho một người.",
 [
 ("Tuấn tới nơi", "Tuấn chạy từ cầu thang bộ lên tầng chín, người ướt đẫm mồ hôi, tay xách vali. Mười hai giờ chín phút, anh đứng trước cửa 904.", "Medium shot", "Tuan arrives breathless at the 904 door carrying a suitcase, his cracked-corner phone in his hand", ["tuan"], "hanhlang", "dem", ""),
 ("Mẹ ở trong kia", "Phương khẽ nói: mẹ anh ngồi ở đầu bàn. Anh đừng sợ, cũng đừng bỏ chạy. Tuấn gật đầu, nắm chặt quai vali bước vào.", "Medium two-shot", "Phuong gently ushers Tuan into the apartment, he steps in with fear and hope on his face", ["tuan", "phuong"], "can904", "dem", ""),
 ("Ghế đầu bàn", "Bà Tư ngồi ở đầu bàn, tay cầm đôi đũa gỗ cũ, nhìn người đàn ông trước mặt rất lâu như chưa nhận ra.", "Wide shot", "Ba Tu sits at the head of the table with old wooden chopsticks, a pale blue light around her, Tuan standing frozen opposite", ["tu", "tuan"], "can904", "am-phu", ""),
 ("Tiếng gọi", "Tuấn quỳ xuống, lắp bắp: má ơi, con về rồi. Con xin lỗi má, con về ăn cơm với má nè.", "Close shot", "Tuan kneels beside the chair, tears streaming, reaching toward Ba Tu's hand", ["tuan", "tu"], "can904", "am-phu", ""),
 ("Đôi đũa dừng lại", "Đôi đũa trong tay bà Tư run lên rồi dừng lại. Gương mặt tái nhợt của bà đã mềm đi, như người vừa nghe thấy điều chờ đợi lâu nay.", "Close shot", "Ba Tu's pale hands trembling with the chopsticks, her face softening", ["tu"], "can904", "am-phu", "The chopsticks slowly lower to the bowl as the pale light warms a little"),
 ("Gắp thức ăn", "Tuấn gắp miếng cá kho vào bát mẹ rồi nghẹn giọng: má ăn đi, con gắp cho má. Cả nhà đứng sau, không ai dám thở mạnh.", "Medium shot", "Tuan places a piece of braised fish into his mother's bowl while Phuong, Ba Sau stand behind him", ["tuan", "tu", "phuong", "sau"], "can904", "am-phu", ""),
 ("Bà ăn", "Bà Tư cúi xuống ăn từng muỗng nhỏ, chậm rãi, như đang giữ lại mùi vị của bữa cơm mình mơ suốt mười lăm năm.", "Close shot", "Ba Tu eats slowly with her eyes closed, a gentle smile starting to form", ["tu"], "can904", "am-ap", ""),
 ("Không ai nói gì", "Không ai nói một lời nào. Chỉ có tiếng đũa chạm bát, tiếng quạt trần quay, và tiếng ai đó khóc rất khẽ trong góc phòng.", "Wide shot", "The whole group seated at the table in silent meal, light from the window warm on their faces, Chu Hai wiping his eyes", ["tuan", "tu", "phuong", "khanh"], "can904", "am-ap", ""),
 ("Lời cảm ơn", "Bà Tư ngẩng lên, nhìn Phương. Môi bà mấp máy thành một câu rất nhỏ, và Phương nghe rõ: cảm ơn con đã cho má ăn.", "Close shot", "Ba Tu looks at Phuong with grateful eyes, her pale lips forming a word, a soft glow around her", ["tu", "phuong"], "can904", "am-ap", ""),
 ("Bóng nhạt dần", "Ánh sáng nhạt dần rơi khỏi vai bà như bụi mịn. Bà đặt đũa xuống, nắm tay con trai, và mỉm cười rất hiền.", "Medium shot", "Ba Tu holds Tuan's hand while light drifts off her shoulders like fine dust, she smiles gently", ["tu", "tuan"], "can904", "am-ap", "Pale light dust drifts from Ba Tu toward the window as her outline fades"),
 ("Chiếc ghế trống", "Mười hai giờ mười bảy phút, chiếc ghế đầu bàn lặng lẽ trống không. Bát cơm sạch trơn, đôi đũa gỗ đặt ngay ngắn bên cạnh.", "Close shot", "The empty chair at the head of the table with a clean bowl and wooden chopsticks laid neatly, warm sunlight on them", ["phuong"], "can904", "am-ap", ""),
 ("Tuấn ở lại", "Tuấn ngồi lại bên bàn rất lâu. Anh quyết định không bán căn nhà. Mỗi trưa anh sẽ nấu một mâm cơm, dù chỉ cho một người.", "Medium shot", "Tuan sits alone at the head of the table with two bowls, looking at the empty chair with a quiet smile", ["tuan"], "can904", "am-ap", ""),
 ("Camera không nhòe nữa", "Từ hôm ấy camera của Phương ghi hình rõ ràng cả ngày. Không còn vệt nhòe, không còn bát cơm tự hiện ra.", "Medium shot", "Phuong checks the camera app on her phone showing a clear picture of the empty sunlit table, smiling in relief", ["phuong"], "can904", "am-ap", ""),
 ("Mâm cơm tầng chín", "Mỗi trưa, bà Sáu, chú Hải và Phương lại góp một món. Cả tầng chín có một bữa cơm chung, và không ai còn ăn một mình.", "Wide shot", "The residents of the ninth floor share dishes at the old table in the bright afternoon, Ba Sau, Chu Hai, Phuong and Khanh laughing", ["phuong", "sau", "hai", "khanh"], "can904", "am-ap", ""),
 ("Một tuần sau", "Một tuần sau, camera lại báo chuyển động lúc mười hai giờ mười. Hình ảnh nhòe, và lần này, hai chiếc ghế cùng lùi ra.", "Wide shot from the camera's view", "The shelf camera view of the table at 12:10 with two chairs pulled back by unseen hands and two faint bowls of steam", ["phuong"], "can904", "am-phu", "Two chairs slide back at once and two thin plumes of steam rise from empty bowls"),
 ]))

posts = []
for arc, yt_title, yt_text, scenes in CH:
    posts.append({"arc": arc, "youtube": {"title": yt_title + " | Truyện ma chung cư", "text": yt_text + "\n\nBạn có dám ngồi ăn cùng không?"},
                  "scenes": [{"title": s[0], "voiceover": s[1], "camera": s[2], "action": s[3], "characters": s[4], "location": s[5], "mood": s[6],
                              **({"motion": s[7]} if s[7] else {})} for s in scenes], "khung_dong": 8})
story = {
    "series": "bua-com-chieu", "name": "Chung cư Sao Mai",
    "niche": "Chuyện chung cư dàn dựng như phim",
    "thu_nghiem": True,
    "title": "Có người ăn cơm trong nhà tôi lúc không ai ở nhà",
    "title_highlight": "lúc không ai ở nhà",
    "summary": "Phương mua căn 904 chung cư Sao Mai và lắp camera. Mỗi trưa lúc mười hai giờ mười, hình nhòe bảy phút rồi trên bàn có một bát cơm đã vơi. Hóa ra người ăn là bà Tư, chủ cũ mất đã mười lăm năm, đang đợi tiếng gọi má của đứa con ở Sydney.",
    "rules": ["Bà Tư chỉ hiện lúc mười hai giờ mười trưa khi trong nhà không ai ngồi ăn cùng. Camera nhòe đúng bảy phút.",
              "Ai ăn một mình trong căn hộ thì bà đói thêm: cô càng ăn, bà càng ăn nhiều, thời gian nhòe càng dài.",
              "Chỉ khi có người ngồi ăn cùng và gọi một tiếng má thì bà mới yên lòng, ăn xong rồi rời đi."],
    "cover": {"characters": ["phuong", "tu"], "location": "can904", "mood": "am-phu",
              "action": "Phuong sits at the old wooden dining table with a bowl of rice in front of her while the pale figure of Ba Tu sits across from her in the opposite chair, both lit by the soft light from the window"},
    "characters": [P, S, H, K, T, U], "locations": LOC, "posts": posts,
}
json.dump(story, open("stories/bua-com-chieu.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ghi xong", sum(len(p["scenes"]) for p in posts), "cảnh")
