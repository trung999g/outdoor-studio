"""Ghi stories/xe-giuong-35-nguoi.json, stories/xe-giuong-35-nguoi/giong.json va giong/dialogue-1..4.txt (phim dai so 4: xe giuong nam).
Chay o thu muc goc du an: PYTHONPATH=. python phan-tich-ngach-moi/viet-xe-giuong.py"""
import json, os, re

NGAN = {"id": "ngan", "name": "Chị Ngân", "age": 31, "role": "Phụ xe, thuộc từng khách, hay đùa để át sợ, rất kỹ chuyện đếm số",
        "que_quan": "Cần Thơ, miền Nam (Tây Nam Bộ)",
        "face": "small round friendly face, quick bright brown eyes, a button nose, a small dimple on the right cheek, tired smile lines",
        "hair": "black hair tied in a high ponytail with a few loose strands",
        "outfit": "a blue bus-company jacket zipped over a white shirt, black trousers, flat canvas shoes",
        "signature_prop": "a cross-body ticket bag with a red ballpoint pen tucked behind the ear",
        "voice": "Nữ miền Nam (Cần Thơ), 28-33 tuổi, giọng nhanh, thân thiện, hay đùa"}
THUC = {"id": "thuc", "name": "Bác Thức", "age": 54, "role": "Tài xế 25 năm, mê tín nhẹ, giữ luật nhà xe không nói ra",
        "que_quan": "Nghệ An, miền Trung",
        "face": "broad weathered face, red tired eyes with heavy lids, a grey stubble beard, deep lines beside the mouth, thick eyebrows",
        "hair": "short greying hair under a faded grey baseball cap",
        "outfit": "a worn dark brown jacket over a checked shirt, loose black trousers, old leather shoes",
        "signature_prop": "a wooden prayer bead chain hanging from the rear-view mirror and held in his hand",
        "voice": "Nam Nghệ An, 50-58 tuổi, giọng Nghệ trầm, chậm"}
MINH = {"id": "minh", "name": "Minh", "age": 22, "role": "Sinh viên năm cuối về quê, duy lý, hay ghi âm bằng điện thoại",
        "que_quan": "Huế, miền Trung",
        "face": "thin pale face, round thin-framed glasses, calm dark eyes, a straight nose, a faint shadow of a moustache",
        "hair": "short messy black hair",
        "outfit": "a grey hoodie, dark jeans, white sneakers, a black backpack on the shoulders",
        "signature_prop": "white wired earphones around the neck and a small wooden fish keychain on the backpack",
        "voice": "Nam Huế, 20-24 tuổi, giọng Huế nhẹ, nói ít, điềm tĩnh"}
HOA = {"id": "hoa", "name": "Cô Hòa", "age": 63, "role": "Về quê giỗ chồng, hay nhắc chuyện cũ, người đầu tiên nghe tiếng có thứ 35",
       "que_quan": "Nam Định, miền Bắc",
       "face": "gentle lined face, soft sad dark eyes, a small mole near the chin, thin pale lips, a kind slow expression",
       "hair": "silver hair pinned in a neat bun",
       "outfit": "a thick brick-coloured knitted cardigan, dark loose trousers, cloth shoes",
       "signature_prop": "a red-brick woollen scarf and a woven basket of banh chung tied with bamboo strips",
       "voice": "Nữ miền Bắc (Nam Định), 60-65 tuổi, giọng từ tốn, chậm"}
KHANH = {"id": "khanh", "name": "Anh Khánh", "age": 38, "role": "Công nhân về quê vợ, đa nghi, bộc trực, người đòi xuống xe giữa đường",
         "que_quan": "Bình Dương, miền Nam",
         "face": "broad stocky face, sharp suspicious eyes, thick eyebrows, a short stubble, a small anchor tattoo on the back of the hand",
         "hair": "short cropped black hair",
         "outfit": "a faded denim jacket over a dark t-shirt, work trousers, worn sneakers",
         "signature_prop": "an old wristwatch with a worn leather strap whose hands stand at ten past two",
         "voice": "Nam miền Nam (Bình Dương), 35-40 tuổi, giọng to, bộc trực, nóng tính"}
LUA = {"id": "lua", "name": "Chị Lụa", "age": 35, "role": "Người thứ 35: đi về cúng 100 ngày của mẹ, chưa tới bến, chỉ cần được gọi tên",
       "que_quan": "Quảng Ngãi, miền Trung",
       "face": "calm quiet face, pale skin, soft tired dark eyes, a straight small nose, a faint sad mouth",
       "hair": "shoulder-length straight black hair under a faded conical palm-leaf hat",
       "outfit": "a grey ba ba blouse with dark trousers, bare simple sandals",
       "signature_prop": "an old paper bus ticket torn in half held in one hand with a blurred seat number",
       "voice": "Nữ Quảng Ngãi, khoảng 35 tuổi, giọng Quảng mộc, nhẹ như hơi thở"}

LOC = [
    {"id": "khoang", "name": "Khoang xe giường nằm ban đêm", "look": "the inside of a night sleeper coach with two rows of double-deck sleeper berths, small curtains, warm yellow reading lights, cold air conditioning, a rubber floor in the narrow aisle, a small screen at the front"},
    {"id": "lai", "name": "Buồng lái và lối đi giữa xe", "look": "the driver's cab and front aisle of a sleeper coach at night, a big steering wheel, a prayer bead chain swinging from the rear-view mirror that shows the whole cabin, a dashboard with dim lights, a plastic floor"},
    {"id": "tram", "name": "Trạm dừng chân km 212", "look": "a roadside rest stop at night with a wide corrugated tin roof, a closed rice eatery, a flickering fluorescent tube, a far toilet block, gravel yard, thick fog, a parked sleeper coach with all windows lit"},
    {"id": "dao", "name": "Đèo sương và am thờ ven đường", "look": "a winding mountain pass road at night in thin fog, a small roadside shrine with a tiny roof and a wind chime, damp asphalt, steep dark slope, a sleeper coach stopped on the road with its lights on"},
    {"id": "ben", "name": "Bến xe lúc rạng sáng", "look": "a bus station at dawn with warm gold light, a covered boarding bay, a sleeper coach arriving, early motorbikes in the distance, a loudspeaker on a pole, a calm hopeful morning"},
]

D, NG, TH, MI, HO, KH, LU = "dan", "ngan", "thuc", "minh", "hoa", "khanh", "lua"
SPEAKER = {D: 1, NG: 2, TH: 3, MI: 4, HO: 5, KH: 6, LU: 7}


def sc(title, segs, camera, action, chars, loc, mood, motion=""):
    return dict(title=title, segs=segs, camera=camera, action=action, chars=chars, loc=loc, mood=mood, motion=motion)


CH = []
CH.append(("Bài 1: Vé thứ ba mươi lăm", "Xe 34 giường, chị phụ xe đếm ra 35 người",
 "Chuyến xe giường nằm rời bến lúc 19 giờ đêm hai mươi tám Tết. Chị Ngân đếm khách và ra ba mươi lăm, dù xe chỉ có ba mươi tư giường.", [
 sc("Ba mươi lăm", [(D, "Xe ba mươi tư giường. Chị phụ xe đếm ba lần, và cả ba lần đều ra ba mươi lăm người.")],
    "Dark wide shot of the coach cabin", "Ngan stands in the dark aisle of the sleeper coach pointing at a berth by the light of a small reading lamp, one berth with a dent in its blanket behind her", ["ngan"], "khoang", "am-phu", "A pale reading lamp flickers once as her hand points at the empty berth"),
 sc("Bác Thức", [(D, "Chiều hai mươi tám Tết, bến xe đông nghẹt. Bác Thức lau gương chiếu hậu, chỉnh chuỗi hạt gỗ, như đã làm suốt hai mươi lăm năm nay.")],
    "Medium shot in the driver's cab", "Thuc wipes the rear-view mirror with his sleeve and straightens the wooden bead chain hanging from it", ["thuc"], "lai", "dem"),
 sc("Soát vé", [(D, "Chị Ngân đứng ở cửa xe, bắt tay từng khách, bấm bút đỏ vào sổ. Ba mươi tư vé, ba mươi tư người, con số chị thuộc như tên mình.")],
    "Medium shot at the coach door", "Ngan at the coach door ticking names in a ticket book with a red pen and shaking hands with boarding passengers", ["ngan"], "khoang", "am-ap"),
 sc("Minh lên xe", [(D, "Minh lên xe, chọn giường sát cửa sổ, chụp ảnh tấm vé rồi nhét tai nghe vào tai. Cậu sinh viên năm cuối chỉ muốn về nhà ăn Tết.")],
    "Medium shot", "Minh in a grey hoodie photographs his ticket with his phone at a window-side berth, earphones in his hands", ["minh"], "khoang", "dem"),
 sc("Giỏ bánh chưng", [(D, "Cô Hòa xếp giỏ bánh chưng buộc dây lạt xuống chân giường."), (HO, "Cô về giỗ chồng. Ba năm rồi, năm nay mới thu xếp được.")],
    "Medium two-shot", "Hoa tucks a woven basket of banh chung tied with bamboo strips beside her berth while telling Ngan quietly", ["hoa", "ngan"], "khoang", "dem"),
 sc("Khánh càu nhàu", [(D, "Anh Khánh lên sau cùng, ném ba lô xuống giường."), (KH, "Xe gì mà trễ nửa tiếng! Tôi còn phải về quê vợ trước giao thừa đấy!")],
    "Medium shot", "Khanh in a denim jacket throws his bag onto a berth and grumbles at the coach staff, arms wide", ["khanh", "ngan"], "khoang", "dem"),
 sc("Rời bến", [(D, "Mười chín giờ, xe rời bến. Đèn thành phố lùi xa sau cửa kính, tiếng động cơ diesel ù đều như một bài ru.")],
    "Wide shot from behind the driver", "Thuc drives the coach out of the bus station through a rear-view mirror showing the cabin, city lights sliding away", ["thuc"], "lai", "dem"),
 sc("Luật của bác", [(TH, "Qua trạm dừng chân, nhớ đếm đầu cho đủ. Đếm đủ mới đi tiếp, cháu nhé."), (D, "Bác Thức dặn rất khẽ, mắt không rời con đường.")],
    "Close shot in the cab", "Thuc speaks quietly to Ngan beside him, eyes on the road, his hand on the bead chain", ["thuc", "ngan"], "lai", "am-phu"),
 sc("Chuyện đi xe đò", [(HO, "Hồi xưa đi xe đò, ai cũng gọi tên nhau trước khi xuống. Xuống mà không ai gọi, là lạc nhau như chơi."), (D, "Cô Hòa kể, mắt nhìn chiếc khăn len đỏ gạch.")],
    "Medium two-shot", "Hoa tells an old story to Minh in the berth beside her, folding her red-brick scarf on her knees", ["hoa", "minh"], "khoang", "hoi-tuong"),
 sc("Ghi âm thử", [(MI, "Em thu tiếng xe cho vui thôi, cô đừng ngại."), (D, "Minh bấm nút ghi âm trên điện thoại, tiếng bíp nhỏ vang lên trong khoang tối.")],
    "Close shot of the phone", "Minh presses record on his phone with a small smile while Hoa watches, a tiny red recording light glowing", ["minh", "hoa"], "khoang", "dem"),
 sc("Đồng hồ dừng", [(KH, "Cái đồng hồ này dừng từ hôm qua, lạ thật. Hai giờ mười, không nhúc nhích."), (D, "Anh Khánh gõ gõ mặt đồng hồ cũ dây da, rồi cười xòa.")],
    "Close shot on the wristwatch", "Khanh taps the glass of his old leather-strap wristwatch frozen at ten past two", ["khanh"], "khoang", "dem"),
 sc("Đếm lần đầu", [(NG, "Em đếm khách nhé! Giường một có không ạ?"), (D, "Chị Ngân đi dọc lối đi, chỉ từng giường, nghe đủ ba mươi tư tiếng có.")],
    "Medium shot along the aisle", "Ngan walks down the aisle pointing at each berth with her red pen, passengers raising hands from the berths", ["ngan"], "khoang", "dem"),
 sc("Thừa một tiếng", [(D, "Chị đếm lại cho chắc, và lần này con số thành ba mươi lăm."), (NG, "Chắc mình đếm trùng ai thôi. Đếm lại nào.")],
    "Close shot", "Ngan stops mid-aisle with a puzzled face, red pen over her ticket book, counting on her fingers again", ["ngan"], "khoang", "am-phu"),
 sc("Sau lưng cô Hòa", [(D, "Cô Hòa khẽ quay lại. Tiếng có thứ ba mươi lăm vừa vang lên ngay sau lưng cô, mà sau lưng chỉ có tấm rèm.")],
    "Over-the-shoulder close shot", "Hoa turns her head slowly toward a closed small curtain behind her berth, her scarf clutched in both hands", ["hoa"], "khoang", "am-phu", "The small curtain behind her stirs very slightly although the air is still"),
 sc("Bản ghi âm", [(D, "Đêm xuống, Minh nghe lại bản ghi âm. Giữa tiếng xe có một tiếng có thật khô, mà lúc ấy không ai trong khoang nói cả.")],
    "Close shot", "Minh in the dim berth listens with earphones to his phone, a waveform glowing on the screen, his eyes widening", ["minh"], "khoang", "am-phu", "The phone screen glow trembles over his glasses"),
 ]))
CH.append(("Bài 2: Trạm dừng chân km 212", "Trạm dừng chân km 212, ba mươi tư người và một tiếng có",
 "Xe dừng ở trạm giữa sương. Đếm ngoài sân đủ ba mươi tư, đếm lại thì thừa một người. Giường mười bảy chưa ai mua vé mà chăn lún xuống.", [
 sc("Vào trạm", [(D, "Xe vào trạm dừng chân cây số hai trăm mười hai. Sương xuống dày, phanh hơi xì một tiếng dài, rồi cửa xe mở ra.")],
    "Wide shot", "The sleeper coach pulls into a rest stop under a tin roof in thick fog, its door opening with a puff of air, Ngan stepping out", ["ngan"], "tram", "am-phu", "Fog drifts slowly under the tin roof around the coach's lit windows"),
 sc("Bác Thức ở lại", [(D, "Khách bước xuống duỗi chân, mua nước. Chỉ có bác Thức ở lại buồng lái, không xuống, tay nắm chặt chuỗi hạt gỗ.")],
    "Medium shot through the windscreen", "Thuc stays alone in the driver's seat gripping the wooden bead chain, eyes fixed on the foggy yard", ["thuc"], "lai", "am-phu"),
 sc("Đếm ngoài sân", [(NG, "Em đếm ngoài sân nhé, mọi người đứng gần lại."), (D, "Dưới mái tôn, chị Ngân đếm đủ ba mươi tư người.")],
    "Wide shot under the tin roof", "Ngan counts passengers gathered in a loose group under the tin roof, Khanh, Hoa and Minh among them, flickering tube light above", ["ngan", "khanh", "hoa", "minh"], "tram", "dem"),
 sc("Giường mười bảy", [(D, "Chị lên xe đếm lại giường. Giường mười bảy chưa ai mua vé, mà tấm chăn hơi lún xuống như có người vừa nằm.")],
    "Medium close shot", "Ngan shines her phone light on a berth where the blanket is slightly pressed down as if someone lay there", ["ngan"], "khoang", "am-phu", "The pressed blanket seems to rise very slowly as if breathing"),
 sc("Khánh nổi nóng", [(KH, "Đếm tới đếm lui làm gì! Đưa danh sách vé đây tôi xem!"), (D, "Anh Khánh giật cuốn sổ trên tay chị Ngân.")],
    "Medium two-shot", "Khanh angrily snatches the ticket book from Ngan's hand under the flickering tube light", ["khanh", "ngan"], "tram", "dem"),
 sc("Danh sách vé", [(D, "Danh sách có đúng ba mươi tư tên. Không tên nào ở giường mười bảy, cũng không ai nhớ đã thấy ai nằm ở đó.")],
    "Close shot of the ticket book", "Ngan and Khanh bend over the open ticket book under the lamp, a finger tracing the list of names", ["ngan", "khanh"], "tram", "dem"),
 sc("Phát lại", [(MI, "Mọi người nghe thử đi. Em thu lúc xe chạy."), (D, "Minh phát bản ghi âm. Có một tiếng có, mà giọng không giống ai trên xe.")],
    "Medium group shot", "Minh holds his phone out to the others under the tin roof, Hoa and Khanh leaning in with uneasy faces", ["minh", "hoa", "khanh"], "tram", "am-phu"),
 sc("Luật xe cũ", [(TH, "Xe này trước kia có người lái khác. Ông dặn, đếm đủ mới đi."), (D, "Bác Thức nói lơ lửng, mắt nhìn xa vào màn sương.")],
    "Medium shot", "Thuc stands at the coach door speaking to Ngan with his eyes on the fog beyond the yard", ["thuc", "ngan"], "tram", "am-phu"),
 sc("Dây lạt", [(D, "Cô Hòa trở lại giường lấy giỏ. Dây lạt quanh giỏ bánh chưng bị ai buộc lại ngay ngắn, nút buộc rất cũ, rất quen.")],
    "Close shot of hands", "Hoa touches the knot of a bamboo strip around her basket that has been neatly retied, her hands trembling", ["hoa"], "khoang", "am-phu"),
 sc("Đồng hồ chạy lại", [(KH, "Toàn trò dọa nhau thôi!"), (D, "Anh Khánh cười gạt đi. Nhưng chiếc đồng hồ cũ chợt chạy lại vài nhịp, rồi dừng đúng hai giờ mười.")],
    "Close shot on the wristwatch", "Khanh laughs nervously while his wristwatch hands twitch and stop again at ten past two", ["khanh"], "tram", "am-phu", "The watch's second hand jerks forward then freezes"),
 sc("Chiếc bàn nhỏ", [(D, "Quán cơm đã đóng cửa, thế mà một chiếc bàn nhỏ chợt sáng đèn. Chén đũa bày sẵn, một chỗ ngồi, một đôi đũa.")],
    "Wide shot", "Ngan and Minh look across the yard at a single small table lit under the dark rice eatery's eave, a bowl and chopsticks set out", ["ngan", "minh"], "tram", "am-phu"),
 sc("Đếm lần ba", [(D, "Chị Ngân đếm lần ba ngoài sân. Chị ra ba mươi lăm, mà ai nhìn quanh cũng chỉ thấy đúng ba mươi tư người.")],
    "Wide shot", "Ngan counts again with her pen raised while Hoa, Minh and Khanh look around the yard in confusion", ["ngan", "hoa", "minh", "khanh"], "tram", "am-phu"),
 sc("Đòi xuống xe", [(KH, "Tôi đi nhờ xe khác! Tôi không ở lại đây!"), (D, "Nhưng ngoài quốc lộ không một chiếc xe nào chạy qua, chỉ có sương và tiếng côn trùng.")],
    "Medium shot at the edge of the yard", "Khanh with his bag over one shoulder stands at the empty foggy roadside waving at nothing", ["khanh"], "tram", "dem"),
 sc("Tắt máy", [(D, "Bác Thức tắt máy. Cả xe im phăng phắc, rồi từ khoang giường trống vọng ra một tiếng có, nhỏ mà rất rõ.")],
    "Wide shot inside the coach", "Ngan, Hoa and Minh stand frozen in the dark aisle, the engine off, all faces turned toward the empty berth", ["ngan", "hoa", "minh"], "khoang", "am-phu", "The reading lights dim one by one as the air conditioning dies"),
 sc("Nửa tấm vé", [(D, "Chị Ngân soi đèn vào khe giường mười bảy. Một tấm vé giấy cũ, xé đôi, rơi ra và chạm sàn nhựa khô khốc.")],
    "Close shot", "Ngan's phone light shows a torn old paper ticket half dropping from the gap of the berth onto the rubber floor", ["ngan"], "khoang", "am-phu", "The torn ticket half settles on the floor and its edge curls slightly"),
 ]))
CH.append(("Bài 3: Danh sách trên vé", "Nửa tấm vé trong sổ tài xế bị giấu nhiều năm",
 "Tấm vé xé đôi dẫn tới người khách thứ ba mươi lăm: chị Lụa, người chưa kịp lên chuyến xe năm xưa. Hai nửa vé ghép lại, tiếng có vang lên giữa đèo.", [
 sc("Tấm vé cũ", [(MI, "Vé này in từ nhiều năm trước. Tên chuyến mờ rồi, nhưng ngày thì còn đọc được."), (D, "Minh nhặt tấm vé lên, soi dưới đèn điện thoại.")],
    "Close shot of the ticket", "Minh holds the torn old ticket under his phone light, Ngan beside him leaning in", ["minh", "ngan"], "khoang", "dem"),
 sc("Giống vé chồng", [(HO, "Giường mười bảy. Chồng cô cũng từng giữ một tấm vé như thế này."), (D, "Cô Hòa nhận ra con số, tay run lên.")],
    "Close shot", "Hoa stares at the old ticket in Minh's hand with wet eyes, her scarf at her mouth", ["hoa", "minh"], "khoang", "hoi-tuong"),
 sc("Thú nhận", [(TH, "Nhà xe nhiều năm nay không bán giường mười bảy vào đêm cuối năm."), (D, "Bác Thức thú nhận, giọng trầm xuống.")],
    "Medium two-shot", "Thuc turns in the driver's seat toward Ngan, shoulders heavy, the bead chain swinging", ["thuc", "ngan"], "lai", "dem"),
 sc("Vì sao", [(NG, "Vì sao hả bác? Bác nói đi, cả xe đang đi chung."), (TH, "Năm xưa xe cũng đỗ ở trạm này, vì đèo lở.")],
    "Close two-shot", "Ngan pleads with Thuc across the cab, Thuc staring ahead at the dark road, hands on the wheel", ["ngan", "thuc"], "lai", "am-phu"),
 sc("Chuyến năm xưa", [(TH, "Hôm đó tài xế cũ đếm đủ rồi cho xe chạy. Có một người chưa lên kịp, mà xe không đợi.")],
    "Medium shot, faded flashback", "Faded flashback of the same rest stop where a coach pulls away while a woman in a palm-leaf hat stands small in the yard far behind", ["thuc"], "tram", "hoi-tuong"),
 sc("Chị Lụa", [(D, "Người ấy là chị Lụa, đi về nhà dự cúng một trăm ngày của mẹ. Chuyến của chị đã dừng ở đây từ năm xưa.")],
    "Medium shot, flashback", "Lua in a grey ba ba blouse and a palm-leaf hat stands alone in the foggy rest stop yard holding a half paper ticket", ["lua"], "tram", "hoi-tuong"),
 sc("Khánh lặng đi", [(D, "Anh Khánh định cãi, rồi chợt lặng đi."), (KH, "Tôi cũng từng bỏ nhà đi không nói lấy một lời. Người ở nhà đợi, tôi biết.")],
    "Close shot", "Khanh lowers his head in the aisle, the anger gone from his face, his hand over the frozen watch", ["khanh"], "khoang", "hoi-tuong"),
 sc("Lên đèo", [(D, "Xe chạy lại, bò lên đèo. Mỗi lần chị Ngân đếm, tiếng có thứ ba mươi lăm lại gần hơn một chút.")],
    "Wide shot on the mountain road", "The sleeper coach climbs a winding foggy pass at night with all windows lit, Ngan visible counting at a window", ["ngan", "thuc"], "dao", "am-phu"),
 sc("Bóng nón lá", [(D, "Trên giường mười bảy hiện ra bóng một người ngồi quay lưng, đội nón lá, lặng như tượng.")],
    "Medium shot from the aisle", "Lua sits with her back turned on berth seventeen wearing a palm-leaf hat under a faint reading light, very still", ["lua"], "khoang", "am-phu", "Her silhouette seems to hold perfectly still while the coach sways around her"),
 sc("Lạnh hơn", [(MI, "Quanh giường mười bảy lạnh hơn hẳn. Điều hòa vẫn y nguyên mà nhiệt độ cứ tụt xuống."), (D, "Minh đưa điện thoại lại gần.")],
    "Close shot", "Minh holds his phone toward berth seventeen, frost-like mist on the screen, breath visible", ["minh"], "khoang", "am-phu"),
 sc("Chỉ vào vé", [(D, "Chị Lụa không nói. Chị chỉ chỉ vào tấm vé xé đôi trên tay chị Ngân, rồi khẽ gật đầu.")],
    "Two-shot", "Lua pointing at the torn ticket held in Ngan's hand, Ngan looking at her without fear", ["lua", "ngan"], "khoang", "am-phu"),
 sc("Nửa vé kia", [(NG, "Còn nửa vé còn lại. Nó phải nằm trong sổ vé của nhà xe, chưa ai đối chiếu."), (D, "Chị Ngân chợt hiểu ra.")],
    "Medium shot", "Ngan realises something and turns toward Thuc at the front, holding the torn half ticket", ["ngan", "thuc"], "lai", "dem"),
 sc("Ngăn tủ", [(D, "Bác Thức lục ngăn tủ buồng lái, tiếng ngăn kéo kim loại rít lên. Nửa vé kia kẹp trong cuốn sổ cũ.")],
    "Close shot of hands", "Thuc pulls out a metal drawer in the cab and lifts an old notebook with a torn ticket half stuck inside", ["thuc"], "lai", "am-phu"),
 sc("Ghép vé", [(D, "Hai nửa vé ghép lại khít nhau. Chữ mực hiện rõ: Lụa, Quảng Ngãi, giường mười bảy.")],
    "Extreme close shot", "Ngan fits two halves of an old ticket together on her palm, Thuc and Hoa watching, blurred ink letters appearing", ["ngan", "thuc", "hoa"], "khoang", "am-phu", "The blurred ink on the joined ticket slowly sharpens"),
 sc("Tiếng có to", [(D, "Đèn khoang tắt phụt. Tiếng có thứ ba mươi lăm vang lên to lần đầu, rồi xe chậm dần, dừng bên am thờ ven đèo.")],
    "Wide shot", "All the lights in the cabin go out as Ngan, Minh, Khanh and Hoa stand still in the dark aisle, a faint glow of a roadside shrine through the window", ["ngan", "minh", "khanh", "hoa"], "khoang", "am-phu", "The cabin lights cut out and the roadside shrine glow slides across the windows"),
 ]))
CH.append(("Bài 4: Đáp một tiếng có", "Cả xe đáp có bằng năm giọng quê cho một người",
 "Cả xe lần lượt đáp có bằng giọng quê mình rồi gọi tên chị Lụa. Hai nửa vé ghép liền, xe xuống đèo, nhưng tiếng có lạ vẫn còn ở chuyến sau.", [
 sc("Am thờ ven đèo", [(D, "Xe dừng bên am thờ nhỏ ven đèo. Sương dày đặc, chuông gió khẽ rung, và không ai dám bước xuống.")],
    "Wide shot", "The sleeper coach stopped beside a tiny roadside shrine on a foggy mountain pass, a wind chime swaying, Thuc and Ngan faces in the windshield", ["thuc", "ngan"], "dao", "am-phu"),
 sc("Điều bác giữ", [(TH, "Luật xe này, ai được gọi tên mà đáp có thì thuộc về chuyến đi. Ai không đáp thì chưa tới bến."), (D, "Bác Thức nói ra điều ông giữ bao năm.")],
    "Medium group shot", "Thuc stands in the aisle speaking to Ngan and Minh, the cabin lights dim and warm", ["thuc", "ngan", "minh"], "khoang", "dem"),
 sc("Gọi chị Lụa trước", [(NG, "Mình gọi tên chị Lụa trước. Cả xe phải đáp nhé, ai cũng phải đáp.")],
    "Medium group shot", "Ngan stands in the aisle addressing Hoa, Khanh and Minh who sit on their berths, listening", ["ngan", "hoa", "khanh", "minh"], "khoang", "dem"),
 sc("Khánh làm gương", [(KH, "Được, tôi làm gương. Khánh, Bình Dương. Có!"), (D, "Anh Khánh miễn cưỡng đứng lên, giọng bớt cộc.")],
    "Medium shot", "Khanh stands from his berth and answers loudly with one hand raised, a reluctant half-smile", ["khanh"], "khoang", "am-ap"),
 sc("Minh tắt máy", [(D, "Minh ghi âm lại, rồi tự bấm tắt. Cậu không muốn bắt lấy tiếng của một người không phải để thu.")],
    "Close shot", "Minh looks at his phone and presses the stop button, then slips it into his pocket", ["minh"], "khoang", "am-ap"),
 sc("Đọc tên", [(D, "Cô Hòa đọc tên từng người như đọc mâm giỗ, chậm rãi và trang trọng, chẳng sót một ai.")],
    "Close shot", "Hoa reads names aloud in her warm brick-coloured cardigan, her scarf in her hands, a soft amber light on her face", ["hoa"], "khoang", "am-ap"),
 sc("Năm giọng quê", [(D, "Từng người đáp có bằng giọng quê mình: Cần Thơ, Nghệ An, Huế, Nam Định, Bình Dương. Tiếng nào cũng rõ và to.")],
    "Wide shot", "Ngan, Thuc, Minh and Khanh each answering in turn, faces lit with warm light along the aisle", ["ngan", "thuc", "minh", "khanh"], "khoang", "am-ap"),
 sc("Gọi lần đầu", [(NG, "Chị Lụa ơi! Chị Lụa Quảng Ngãi, chị có đó không?"), (D, "Chị Ngân gọi lần đầu, không ai đáp.")],
    "Close shot", "Ngan calls toward berth seventeen with her hands cupped, her voice shaking, the berth seemingly empty", ["ngan"], "khoang", "am-phu"),
 sc("Gọi lần hai", [(D, "Chị Ngân gọi lần hai. Bóng ngồi quay lưng ở giường mười bảy khẽ ngẩng đầu lên, chiếc nón lá nghiêng đi.")],
    "Medium shot", "Lua on berth seventeen raises her head slightly, the palm-leaf hat tilting, Ngan watching hopefully", ["ngan", "lua"], "khoang", "am-phu", "The palm-leaf hat tilts slowly as she lifts her head"),
 sc("Giọng Quảng", [(HO, "Lụa ơi, về thôi con. Mẹ con đợi, nhà đợi."), (D, "Cô Hòa gọi lần ba, bằng giọng Quảng học lõm từ một người bạn cũ.")],
    "Two-shot", "Hoa reaches a hand gently toward Lua on the berth, tears on her cheeks, Lua facing her at last", ["hoa", "lua"], "khoang", "hoi-tuong"),
 sc("Chị Lụa đáp", [(LU, "Dạ, có. Em đây."), (D, "Chị Lụa đáp bằng giọng Quảng Ngãi, nhẹ như hơi thở. Cả xe nghe rõ từng chữ.")],
    "Close shot", "Lua gives a small peaceful smile and answers softly, Ngan beside her with eyes full of tears", ["lua", "ngan"], "khoang", "am-ap"),
 sc("Vé liền lại", [(D, "Hai nửa tấm vé ghép liền, chữ mực nhòe đi. Giường mười bảy trống, tấm chăn phẳng phiu như chưa từng có ai nằm.")],
    "Close shot then wide", "A joined old ticket lies on berth seventeen's smooth blanket, the berth empty, soft warm reading light on it", ["ngan"], "khoang", "am-ap", "The ticket's ink fades gently and a wind chime glints in the window"),
 sc("Xuống đèo", [(D, "Xe chạy xuống đèo, êm và chậm. Đồng hồ trên tay anh Khánh tích tắc trở lại, đều như nhịp thở.")],
    "Close shot", "Khanh looks at his wristwatch whose second hand ticks again, a warm glow in the cabin, a small relieved smile", ["khanh"], "khoang", "am-ap"),
 sc("Bến xe cuối", [(D, "Bến xe lúc rạng sáng. Chị Ngân đếm ba mươi tư, không thừa ai, và mọi người đáp có như một lời chào.")],
    "Wide shot", "Ngan stands at the coach door in the warm dawn counting passengers stepping down, Hoa, Minh and Khanh smiling", ["ngan", "hoa", "minh", "khanh"], "ben", "am-ap"),
 sc("Chuyến sau", [(D, "Tối hôm sau, chuyến khác đếm ba mươi tư. Bản ghi âm của Minh có thêm tiếng cảm ơn rất khẽ, rồi một tiếng có lạ từ giường chín.")],
    "Close shot", "Minh in a dark berth listens to a new recording with earphones, a waveform on his phone, his glasses reflecting the screen, a faint nod and uneasy smile", ["minh"], "khoang", "am-phu", "A tiny extra waveform spike flickers on the phone screen"),
 ]))

posts, giong, dialogues = [], [], []
for arc, yt_title, yt_text, scenes in CH:
    out, gsegs, lines = [], [], []
    for no, s in enumerate(scenes, 1):
        vo = " ".join(t if w == D else "“" + t + "”" for w, t in s["segs"])
        for w, t in s["segs"]:
            gsegs.append([no, w, t if w == D else "“" + t + "”"])
            lines.append(f"Speaker {SPEAKER[w]}: {t}")
        sce = {"title": s["title"], "voiceover": vo, "camera": s["camera"], "action": s["action"], "characters": s["chars"],
               "location": s["loc"], "mood": s["mood"]}
        if s["motion"]:
            sce["motion"] = s["motion"]
        out.append(sce)
    giong.append(gsegs)
    dialogues.append("\n".join(lines) + "\n")
    posts.append({"arc": arc, "youtube": {"title": yt_title + " | Truyện ma xe khách", "text": yt_text + "\n\nNếu là bạn, bạn có dám đáp có trên chuyến xe đêm ấy không?"},
                  "scenes": out, "khung_dong": 8})

story = {
    "series": "xe-giuong-35-nguoi", "name": "Chuyến Xe Ba Mươi Lăm",
    "niche": "Chuyện ma xe khách đêm dàn dựng như phim",
    "thu_nghiem": True,
    "title": "Xe 34 giường, tài xế đếm được 35 người",
    "title_highlight": "đếm được 35 người",
    "summary": "Chuyến xe giường nằm 34 chỗ rời bến lúc 19 giờ đêm hai mươi tám Tết. Qua trạm dừng chân, chị phụ xe đếm khách và ra con số 35, mỗi lần tiếng đáp có thứ 35 lại vang từ một giường khác. Muốn xe tới bến, cả xe phải lần lượt đáp một tiếng có thật to.",
    "rules": ["Ai được đếm mà đáp có thì thuộc về chuyến đi này; ai không đáp thì chưa tới bến.",
              "Qua trạm dừng chân phải đếm đầu cho đủ rồi xe mới được chạy tiếp.",
              "Đêm cuối năm nhà xe không bán giường mười bảy."],
    "cover": {"characters": ["ngan", "lua"], "location": "khoang", "mood": "am-phu",
              "action": "Seen from the back of the dark sleeper coach cabin down the aisle between two rows of berths, Ngan holds a torn half ticket under a small reading lamp while on berth seventeen Lua sits with her back turned wearing a palm-leaf hat in a faint pale light"},
    "characters": [NGAN, THUC, MINH, HOA, KHANH, LUA], "locations": LOC, "posts": posts,
}
json.dump(story, open("stories/xe-giuong-35-nguoi.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
os.makedirs("stories/xe-giuong-35-nguoi/giong", exist_ok=True)
json.dump(giong, open("stories/xe-giuong-35-nguoi/giong.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for i, text in enumerate(dialogues, 1):
    with open(f"stories/xe-giuong-35-nguoi/giong/dialogue-{i}.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(re.sub("[“”\"]", "", text))
print("ghi xong", sum(len(p["scenes"]) for p in posts), "canh")
