"""Ghi stories/may-so-13.json, stories/may-so-13/giong.json va giong/dialogue-1..4.txt, giong/hook-may13.txt (phim dai so 5: tiem net).
Chay o thu muc goc du an: PYTHONIOENCODING=utf-8 PYTHONPATH=. python phan-tich-ngach-moi/viet-may-13.py"""
import json, os, re

PHAT = {"id": "phat", "name": "Phát", "age": 24, "role": "Sinh viên làm ca đêm, người kể chuyện, hay gõ sai chữ rùi và ba chấm cuối câu, chưa kể tên mình cho ai trong tiệm",
        "que_quan": "Sài Gòn (TP.HCM), miền Nam",
        "face": "narrow tired face, dark circles under sharp dark eyes, thin straight eyebrows, a small mole under the left eye, slightly chapped lips",
        "hair": "black medium-length hair falling over the forehead",
        "outfit": "an olive green bomber jacket over a black t-shirt, dark jeans, white sneakers",
        "signature_prop": "a cracked-screen smartphone in one hand and a blank night-shift lanyard card hanging on the chest",
        "voice": "Nam Sài Gòn, 22-26 tuổi, giọng trẻ, hơi mệt, nói nhanh khi sợ"}
TU = {"id": "tu", "name": "Chú Tư", "age": 58, "role": "Chủ tiệm net, hay ngủ gục, giữ ba luật cũ và không bao giờ giải thích",
      "que_quan": "Tiền Giang, miền Nam (Tây Nam Bộ)",
      "face": "round heavy face with soft jowls, droopy sleepy eyelids, thick grey eyebrows, deep lines at the corners of the mouth",
      "hair": "thin grey hair combed flat to one side",
      "outfit": "a faded checked short-sleeve shirt over a white undershirt, loose grey trousers, rubber sandals",
      "signature_prop": "an old ledger book with a red cloth cover tucked under one arm and a plastic pen on a string",
      "voice": "Nam miền Tây (Tiền Giang), 55-60 tuổi, giọng ngái ngủ, chậm, trầm"}
NA = {"id": "na", "name": "Bé Na", "age": 16, "role": "Cháu ngoại chú Tư, nhà sau tiệm, khách quen từ nhỏ, nhanh miệng, thấy bóng ngồi máy 13",
      "que_quan": "Sài Gòn (TP.HCM), miền Nam",
      "face": "small round face with soft cheeks, big curious bright eyes, a small nose, a gentle gap between the front teeth when she smiles",
      "hair": "black hair in two low pigtails tied with pink scrunchies",
      "outfit": "a loose yellow hoodie over a white school blouse, a grey pleated skirt, canvas shoes",
      "signature_prop": "a plastic cup of milk tea held with both hands and a small bunny charm on a phone",
      "voice": "Nữ Sài Gòn, 15-17 tuổi, giọng trong, nhanh, hay hỏi"}
DUY = {"id": "duy", "name": "Anh Duy", "age": 35, "role": "Kỹ thuật viên của tiệm, nói ít, khôi phục log, giữ điện cho máy 13",
       "que_quan": "Quảng Nam, miền Trung",
       "face": "long thin face with deep-set calm eyes, straight thin eyebrows, a faint scar over the left eyebrow, a lean jaw",
       "hair": "short black hair with a few white strands at the temples",
       "outfit": "a dark grey work vest with many pockets over a black t-shirt, cargo trousers, black work boots",
       "signature_prop": "a USB drive on a black cord around the neck and a small flashlight in the vest pocket",
       "voice": "Nam Quảng Nam, 33-38 tuổi, giọng Quảng trầm, nói ngắn"}
KHACH = {"id": "khach13", "name": "Khách số 13", "age": 24, "role": "Tài khoản khach_13: người trực thứ mười hai chưa từng ký, tên Khôi, ngồi máy 13 chín năm",
         "que_quan": "Không rõ, giọng miền Nam",
         "face": "gaunt pale young face, deep sunken red-rimmed eyes, thin straight eyebrows, dry cracked lips, a faint blue monitor glow on the skin",
         "hair": "short flat black hair, unwashed",
         "outfit": "a faded dark-blue net-cafe staff polo shirt too big for thin shoulders, old slim jeans",
         "signature_prop": "thin pale fingers resting on a keyboard and a faded staff name tag with a blurred scrawl on the polo",
         "voice": "Nam trẻ, giọng phẳng và hơi nghẹt như qua loa máy, nói chậm và khẽ"}

LOC = [
    {"id": "tiem", "name": "Tiệm net đầu hẻm Gò Vấp", "look": "a small 24-hour internet cafe at the mouth of a narrow alley at night, two rows of old computers under cold fluorescent tubes, a cluttered front counter with a ledger and a rice cooker, a back door to a family house, a dim last desk at the far end with a dead monitor, humming fans, cables on the floor"},
    {"id": "cau", "name": "Cầu Sài Gòn lúc ba giờ sáng", "look": "the steel Saigon Bridge at 3 a.m. seen from the walkway, rows of yellow lamps along the span, a steel railing, black river below with thin mist, a ramp leading up, a few container trucks far away, eleven smartphones standing upright along the railing with their screens glowing and nobody holding them"},
    {"id": "pho", "name": "Đường Nguyễn Huệ vắng lúc ba giờ sáng", "look": "Nguyen Hue walking street in Ho Chi Minh City at 3 a.m., empty wide pavement, two rows of trees, warm yellow decorative lights, the long straight perspective down to the river, no people, a lone motorbike parked at the kerb"},
    {"id": "caoc", "name": "Cao ốc cũ quận 5 và thang máy tầng 13", "look": "an old tall residential-commercial building in District 5 at night, a dusty glass lobby with no guard, a single old elevator with a brass panel whose floor display skips from twelve to fourteen with one blank unlabeled button between, a dark corridor with peeling paint and damp stains"},
    {"id": "phong", "name": "Phòng net bỏ hoang tầng 13", "look": "an abandoned internet room with thirteen desks in a row, dusty old CRT-style black monitors, cobwebs, a cracked ceiling, plastic chairs under sheets of dust, only the thirteenth monitor glowing cold blue, fans humming, a glass door with frosted glass"},
]

D, PH, TUU, NAA, DU, KH = "dan", "phat", "tu", "na", "duy", "khach13"
SPEAKER = {D: 1, PH: 2, TUU: 3, NAA: 4, DU: 5, KH: 6}


def sc(title, segs, camera, action, chars, loc, mood, motion=""):
    return dict(title=title, segs=segs, camera=camera, action=action, chars=chars, loc=loc, mood=mood, motion=motion)


CH = []
CH.append(("Bài 1: Tin nhắn dở dang", "Máy số 13 tự bật lúc 3 giờ 13, màn hình gõ dở tên tôi",
 "Ba giờ mười ba, máy số mười ba tự bật và gõ dở một tin nhắn gọi đúng tên Phát, sai đúng chữ Phát hay sai. Chú Tư dặn ba luật, và Phát vừa chạm vào luật đầu tiên.", [
 sc("Ba giờ mười ba", [(D, "Ba giờ mười ba. Màn hình máy số mười ba tự bật. Trên đó đang gõ dở một tin nhắn gửi cho tôi. Mà tôi chưa kể tên mình cho ai trong tiệm này.")],
    "Close shot over the shoulder", "Phat stands frozen in the dark internet cafe staring at the last desk where a monitor glows cold blue with a half typed chat message, the cursor blinking", ["phat"], "tiem", "am-phu", "The blinking cursor adds one more letter to the half typed message"),
 sc("Ba ngày trước", [(D, "Ba ngày trước, tôi nhận ca đêm ở tiệm net đầu hẻm, Gò Vấp. Mười hai tiếng, bảy chục nghìn một đêm. Tôi chỉ cần tiền trọ.")],
    "Medium shot at the counter", "Phat in an olive bomber jacket stands at the front counter of the small cafe with a backpack on one shoulder, looking around at rows of old computers", ["phat"], "tiem", "dem"),
 sc("Chú Tư", [(D, "Chủ tiệm là chú Tư, ngủ gục trên ghế như đã ngủ cả chục năm."), (TUU, "Cậu nhỏ làm được thì làm. Chú dặn ba luật, nhớ kỹ.")],
    "Medium two-shot", "Tu sits slumped on a chair behind the counter half asleep, one eye open, a red cloth ledger under his arm, speaking to Phat", ["tu", "phat"], "tiem", "dem"),
 sc("Hai luật đầu", [(TUU, "Một, sau ba giờ sáng đừng ngồi máy mười ba. Hai, máy tự bật thì đừng tắt, cứ để nó chơi hết ván."), (D, "Chú nói như đọc thuộc lòng.")],
    "Close shot", "Tu lifts two fingers with heavy eyelids, his voice flat, Phat listening with a frown at the counter", ["tu", "phat"], "tiem", "am-phu"),
 sc("Luật thứ ba", [(TUU, "Ba. Ai trả lời tin nhắn của khách mười ba thì phải trả lời đến cùng."), (PH, "Khách nào ạ? Máy đó đâu có ai."), (TUU, "Thì chú dặn vậy.")],
    "Medium two-shot", "Tu raises three fingers while Phat looks puzzled, a dim fluorescent tube flickering above the counter", ["tu", "phat"], "tiem", "am-phu"),
 sc("Bé Na", [(NAA, "Anh mới hả? Máy mười ba ở cuối dãy đó. Em chơi đây từ nhỏ, chưa thấy ai ngồi."), (D, "Na là cháu ngoại chú Tư, nhà sau tiệm.")],
    "Medium shot", "Na in a yellow hoodie holds a plastic cup of milk tea with both hands and points toward the far end of the cafe, smiling with curiosity", ["na", "phat"], "tiem", "am-ap"),
 sc("Anh Duy", [(D, "Anh Duy, kỹ thuật viên, đi một vòng kiểm tra dây mạng."), (DU, "Máy mười ba không có trong sơ đồ mạng. Đừng hỏi anh.")],
    "Medium shot", "Duy in a work vest crouches beside a patch panel with a flashlight, a cable ring on his shoulder, looking at the last desk with a still face", ["duy", "phat"], "tiem", "dem"),
 sc("Dây không cắm", [(D, "Tôi tới xem máy mười ba. Màn hình đen, đèn nguồn tắt. Sợi dây nguồn nằm dưới sàn, đầu dây không cắm vào đâu.")],
    "Close shot on the floor", "Phat crouches by the last desk and holds up a power cable whose plug ends in the air beside an empty wall socket, the monitor dark behind him", ["phat"], "tiem", "dem"),
 sc("Hai giờ năm mươi tám", [(D, "Hai giờ năm mươi tám, tôi đếm tiền trong ví. Một trăm mười ba nghìn, để mai đóng tiền trọ. Cả tiệm im, chỉ có tiếng quạt.")],
    "Medium close shot", "Phat sits at the front counter counting a few banknotes from a worn wallet under a lamp, rows of empty seats behind him", ["phat"], "tiem", "dem"),
 sc("Tự bật", [(D, "Ba giờ mười ba. Quạt máy mười ba quay vù lên, màn hình sáng xanh. Dây nguồn vẫn nằm dưới sàn.")],
    "Wide shot down the cafe", "At the far end the thirteenth monitor lights up cold blue by itself and its fan spins, Phat small in the foreground with the wallet still in his hand", ["phat"], "tiem", "am-phu", "The cold blue light creeps across the floor toward Phat's shoes"),
 sc("Tin nhắn gõ dở", [(D, "Một khung chat hiện ra, từng chữ nhảy lên. Không bàn tay nào chạm phím."), (KH, "Phát ơi, ra cầu đi, mình đang đợi rùi...")],
    "Close shot on the monitor", "Phat leans toward the glowing monitor where a chat box types a half finished message letter by letter, his reflection faint on the glass", ["phat", "khach13"], "tiem", "am-phu"),
 sc("Lỗi chính tả", [(D, "Tôi lạnh cả người. Chữ rùi viết sai đúng kiểu tôi hay sai. Ba chấm cuối câu cũng là thói quen của tôi.")],
    "Close shot", "Phat's wide eyes lit by the blue monitor, his own phone in his hand showing an old chat full of the same typo", ["phat"], "tiem", "am-phu"),
 sc("Gọi chú Tư", [(PH, "Chú ơi, máy mười ba tự bật! Có tin nhắn gọi tên con!"), (TUU, "Đừng tắt. Cứ để nó chơi hết ván..."), (D, "Chú ngái ngủ rồi ngáy tiếp.")],
    "Medium two-shot", "Phat shakes the shoulder of Tu who is asleep on the chair with his mouth open and one hand raised lazily, the blue monitor glowing far behind", ["phat", "tu"], "tiem", "am-phu"),
 sc("Nhật ký máy", [(D, "Tôi mở nhật ký kết nối. Dòng cuối ghi lệnh gọi từ khu chân Cầu Sài Gòn, đúng ba giờ mười ba phút.")],
    "Close shot of the screen", "Phat reads a plain connection log on the thirteenth monitor, lines of grey code, his finger hovering near but not touching the glass", ["phat"], "tiem", "am-phu", "A single line of the log blinks as if just written"),
 sc("Cuốn sổ", [(D, "Sáu giờ sáng, màn hình tự tắt. Chú Tư tỉnh dậy, không giải thích gì, chỉ đẩy qua quầy cuốn sổ bìa vải đỏ."), (TUU, "Đọc đi rồi tính.")],
    "Medium close shot", "Tu pushes the red cloth ledger across the counter toward Phat in the first grey light of morning, the monitor at the far end now dark", ["tu", "phat"], "tiem", "dem"),
 ]))
CH.append(("Bài 2: Cuốn sổ ghi ca", "Cuốn sổ ghi ca có mười một chữ ký và một dòng trống",
 "Sổ ghi ca có mười một chữ ký, mỗi người nghỉ sau đúng mười ba đêm. Bé Na kể thấy bóng ngồi máy mười ba, rồi Phát ra Cầu Sài Gòn lúc ba giờ sáng và thấy một dãy điện thoại sáng màn hình.", [
 sc("Mười một chữ ký", [(D, "Cuốn sổ ghi ca có mười một chữ ký, mỗi chữ ký kèm đúng mười ba dòng ngày trực. Hết mười ba dòng, tên ấy không xuất hiện nữa.")],
    "Close shot on the open ledger", "Phat turns the pages of the red cloth ledger on the counter, columns of different handwritten signatures, each followed by a short block of dates", ["phat"], "tiem", "dem", "A page slowly turns by itself a few millimetres"),
 sc("Không đuổi ai", [(TUU, "Chú không đuổi ai hết. Trực đủ mười ba đêm là họ nghỉ, người thì về quê, người thì đổi số."), (D, "Chú vừa nói vừa nhìn chỗ khác.")],
    "Medium two-shot", "Tu avoids Phat's eyes and looks at the rice cooker while Phat holds the ledger, the cafe lit by a single tube", ["tu", "phat"], "tiem", "dem"),
 sc("Người thứ năm", [(D, "Dòng ghi chú của người thứ năm chỉ có bốn chữ viết nghiêng: nghỉ sau đêm ở cầu. Mực còn rõ như mới viết hôm qua.")],
    "Close shot", "Phat's finger rests under a short slanted note at the bottom of one signature block in the ledger, the ink dark and fresh", ["phat"], "tiem", "am-phu"),
 sc("Dòng mười hai", [(D, "Giữa dòng mười một và mười ba có một dòng trống kẻ sẵn."), (TUU, "Người thứ mười hai nhận ca rồi, mà chưa kịp ký.")],
    "Close shot", "Tu taps a blank ruled line in the ledger with a thick finger while Phat leans in, the empty row between two signatures clearly visible", ["tu", "phat"], "tiem", "am-phu"),
 sc("Bé Na kể", [(NAA, "Em thấy rồi anh. Hôm nọ em dậy uống nước, có bóng người ngồi máy mười ba. Ngón tay gõ phím mà không có tiếng.")],
    "Medium shot", "Na whispers to Phat at the counter with wide eyes, hugging her milk tea, the dim last desk visible behind her", ["na", "phat"], "tiem", "am-phu"),
 sc("Im như phim câm", [(NAA, "Em nghe rõ luôn. Im re như trong phim câm."), (D, "Na nói nhỏ, tay ôm chặt ly trà sữa.")],
    "Close shot", "Na mimes typing in the air with her fingers curled around the cup, her face pale, fluorescent light flickering above", ["na"], "tiem", "am-phu"),
 sc("Đêm thứ hai", [(D, "Đêm thứ hai, ba giờ mười ba, máy mười ba lại bật. Dòng chữ lần này hiện đủ."), (KH, "Sao anh chưa ra cầu? Mình đợi lâu rồi.")],
    "Wide shot", "The thirteenth monitor glows cold blue at the far end while Phat stands rigid near the counter holding his phone, the chat message fully written", ["phat", "khach13"], "tiem", "am-phu"),
 sc("Nhờ anh Duy", [(PH, "Anh Duy, trông tiệm giùm em một chút."), (DU, "Đi đâu."), (PH, "Ra Cầu Sài Gòn."), (DU, "Ừ. Về trước bốn giờ.")],
    "Medium two-shot", "Phat zips his bomber jacket and talks to Duy who sits calmly with a flashlight in his vest, Duy giving a small nod", ["phat", "duy"], "tiem", "dem"),
 sc("Dốc lên cầu", [(D, "Tôi chạy xe lên dốc Cầu Sài Gòn. Đèn vàng kéo dài hai bên, xe container thưa dần, gió sông lạnh.")],
    "Wide shot", "Phat rides a motorbike up the ramp of the steel Saigon Bridge at 3 a.m. under rows of yellow lamps, a container truck far ahead, mist from the river", ["phat"], "cau", "dem"),
 sc("Dãy điện thoại", [(D, "Người ta đồn trên cầu ba giờ đêm có điện thoại bỏ lại. Tôi thấy thật: mười một chiếc dựng dọc lan can, màn hình sáng, không ai cầm.")],
    "Wide shot along the railing", "Eleven smartphones stand upright along the steel railing of the Saigon Bridge, all screens glowing the same pale blue, Phat standing small and alone at the end of the row", ["phat"], "cau", "am-phu", "All eleven screens flicker once together"),
 sc("Mười một màn hình", [(D, "Mười một màn hình cùng mở một khung chat, cùng một dòng chữ đang gõ. Giữa chiếc thứ mười một và mép cầu có một khoảng trống.")],
    "Close shot", "Phat bends over the glowing phones on the railing, each showing an identical half typed chat, a visible gap in the row beyond the last phone", ["phat"], "cau", "am-phu"),
 sc("Điện thoại rung", [(D, "Điện thoại của tôi rung trong túi. Tin nhắn từ tài khoản lạ."), (KH, "Cảm ơn đã ra. Còn một ván nữa thôi.")],
    "Close shot", "Phat holds his cracked-screen phone near his face on the bridge, the screen lighting his eyes with the same pale blue, the river dark behind", ["phat"], "cau", "am-phu", "A tiny ripple of mist rolls along the railing"),
 sc("Không trả lời", [(D, "Ngón tay tôi dừng trên màn hình. Tôi nhớ luật thứ ba, nên không gõ một chữ.")],
    "Close shot", "Phat's thumb hovers above the phone keyboard without touching it, his jaw tight, a crumpled receipt fluttering out of his jacket pocket", ["phat"], "cau", "am-phu"),
 sc("Về tiệm", [(D, "Bốn giờ kém năm, tôi về tới tiệm. Anh Duy ngồi trước máy mười ba, khoanh tay."), (DU, "Cả đêm nó gõ phím. Không ai ngồi.")],
    "Medium two-shot", "Duy sits facing the dark far monitor with his arms crossed and his flashlight beside him, Phat just back at the door with the night wind in his jacket", ["duy", "phat"], "tiem", "am-phu"),
 sc("Vết hằn", [(D, "Anh Duy nghiêng cuốn sổ dưới đèn bàn. Ở dòng mười ba hiện một vết hằn bút chì."), (DU, "Phát. Em tên Phát?"), (PH, "Dạ. Sao anh biết?"), (DU, "Nó hằn từ trước em tới.")],
    "Close shot", "Duy tilts the red ledger under a desk lamp so a faint pencil impression of a name shows on the thirteenth line, Phat staring with tight lips", ["duy", "phat"], "tiem", "am-phu", "The faint pencil impression darkens a little under the lamp"),
 ]))
CH.append(("Bài 3: Khách số 13", "Tài khoản khach_13 tạo chín năm trước, đêm nào cũng nạp tiền",
 "Anh Duy khôi phục nhật ký và thấy tài khoản khach_13 tạo từ chín năm trước, nạp đúng số tiền trong ví Phát. Phát trả lời dù biết luật, rồi cả nhóm lên tầng mười ba của một cao ốc cũ ở quận năm.", [
 sc("Kéo nhật ký", [(D, "Anh Duy kéo lại nhật ký máy chủ từ ngày tiệm mở. Anh lặng lẽ gõ một tiếng đồng hồ, rồi xoay màn hình về phía tôi.")],
    "Medium shot over the shoulder", "Duy types at the server desk at the back of the cafe and turns a monitor toward Phat, long lines of plain log text on the screen", ["duy", "phat"], "tiem", "dem"),
 sc("Tài khoản lạ", [(DU, "Tài khoản khach mười ba, tạo chín năm trước. Không email, không số điện thoại, không ai đăng ký.")],
    "Close shot on the screen", "Duy points at a line on the monitor with the tip of a screwdriver, his face lit white, Phat's worried face beside him", ["duy", "phat"], "tiem", "dem"),
 sc("Nạp tiền", [(D, "Mỗi đêm khách mười ba được nạp tiền. Đêm đầu một trăm mười ba nghìn, đúng bằng số trong ví tôi lúc hai giờ năm mươi tám.")],
    "Close shot", "Phat stares at a log table on the monitor with a column of amounts while his own thin wallet lies open on the desk beside the keyboard", ["phat"], "tiem", "am-phu"),
 sc("Ví của em", [(D, "Đêm qua ví tôi còn chín mươi nghìn lẻ năm trăm. Nó nạp đúng chín mươi nghìn năm trăm."), (DU, "Nó biết ví em còn bao nhiêu.")],
    "Medium two-shot", "Duy holds the wallet open and shows Phat the coins inside, then glances at the log on the screen, both faces serious", ["duy", "phat"], "tiem", "am-phu"),
 sc("Phát trả lời", [(D, "Đêm thứ ba, máy mười ba bật. Tôi biết luật, nhưng tay tôi vẫn gõ."), (PH, "Bạn là ai?")],
    "Close shot on the hands", "Phat sits at the thirteenth desk for the first time, his fingers over the keyboard, the monitor glowing blue on his face", ["phat"], "tiem", "am-phu", "Letters appear on the screen in answer as his fingers stop"),
 sc("Người thứ mười hai", [(KH, "Mình là người trực thứ mười hai. Mình chưa kịp ký."), (D, "Chữ hiện lên chậm, như người gõ đang run.")],
    "Close shot on the monitor", "A cold blue chat window fills the monitor in front of Phat, a pale gaunt reflection of a young man faintly visible in the glass behind Phat's face", ["phat", "khach13"], "tiem", "am-phu"),
 sc("Vì sao là tôi", [(PH, "Sao bạn biết tên tôi?"), (KH, "Vì bạn là người thứ mười ba. Mình chờ bạn chín năm.")],
    "Close two-shot split by the glass", "Phat's face at the monitor and the pale young Khach13 faintly mirrored in the screen looking back at him with sunken eyes", ["phat", "khach13"], "tiem", "am-phu"),
 sc("Na thấy", [(NAA, "Anh Phát! Anh đang nói chuyện với ai? Cái ghế bên cạnh anh lún xuống kìa!"), (D, "Na đứng ở cửa sau, mặt tái đi.")],
    "Wide shot", "Na stands at the back door of the cafe pointing at an empty plastic chair next to Phat whose seat cushion is visibly pressed down, her other hand over her mouth", ["na", "phat"], "tiem", "am-phu", "The empty chair seat slowly sinks by another centimetre"),
 sc("Chú Tư kể", [(TUU, "Tiệm cũ của chú ở một cao ốc quận năm. Chín năm trước cậu Khôi nhận ca, đêm thứ mười ba thì mất dạng."), (D, "Chú Tư đưa tờ giấy nhàu: tầng mười ba.")],
    "Medium two-shot", "Tu fully awake for once sits on the stool with a crumpled paper in his shaking hand, Phat and Duy listening beside the counter", ["tu", "phat", "duy"], "tiem", "hoi-tuong"),
 sc("Đường Nguyễn Huệ", [(D, "Anh Duy chở tôi chạy dọc đường Nguyễn Huệ lúc ba giờ sáng. Phố đi bộ vắng tanh, hai hàng cây im lìm, chỉ có đèn vàng.")],
    "Wide shot", "Duy rides a motorbike down the long empty Nguyen Hue walking street with Phat on the back seat, trees and warm yellow lights on both sides", ["duy", "phat"], "pho", "dem"),
 sc("Cao ốc cũ", [(D, "Người ta đồn ở quận năm có một cao ốc cũ, nhiều tầng tắt đèn. Cửa kính phủ bụi, không bảo vệ, chỉ một thang máy còn chạy.")],
    "Wide low-angle shot", "Duy and Phat stand in a dusty glass lobby of an old tall building at night, one old elevator open and lit at the end of the empty hall", ["duy", "phat"], "caoc", "am-phu"),
 sc("Thang máy", [(D, "Bảng số thang máy nhảy từ mười hai lên mười bốn. Nhưng nút giữa không có số, tôi ấn thử. Thang máy rung lên, rồi dừng.")],
    "Close shot on the elevator panel", "Phat's finger presses a blank unlabeled button between twelve and fourteen on a brass elevator panel, Duy's flashlight on the display", ["phat", "duy"], "caoc", "am-phu", "The floor display flickers and skips a number"),
 sc("Hành lang", [(D, "Cửa mở ra hành lang tối, mùi ẩm, tiếng quạt máy tính vọng từ cuối dãy. Anh Duy đi trước, đèn pin quét lên cửa kính mờ.")],
    "Wide shot down the corridor", "Duy walks ahead down a dark peeling corridor with his flashlight beam on a frosted glass door at the end, Phat behind him", ["duy", "phat"], "caoc", "am-phu"),
 sc("Phòng net bỏ hoang", [(D, "Mười ba cái bàn, mười hai màn hình đen phủ bụi. Chỉ máy mười ba sáng xanh, đã mở sẵn dòng chữ: Chào Phát. Còn một ván.")],
    "Wide shot", "An abandoned internet room with thirteen dusty desks in a row, twelve dead monitors and only the thirteenth glowing blue, Phat and Duy in the doorway", ["phat", "duy"], "phong", "am-phu", "The thirteenth monitor's glow pulses once like a breath"),
 sc("Cửa đóng", [(D, "Tôi ngồi xuống, chân tự bước. Cánh cửa sau lưng đóng sầm, đèn pin anh Duy vụt tắt."), (DU, "Phát! Em đừng tắt máy!")],
    "Medium shot", "Phat sits down at the thirteenth desk in the abandoned room with the glass door swinging shut behind him and Duy's flashlight beam cut off at the doorway", ["phat", "duy"], "phong", "am-phu", "The frosted glass door closes and the blue glow grows on Phat's face"),
 ]))
CH.append(("Bài 4: Chơi hết ván", "Ván cuối ở tầng 13: gỡ tên khỏi cuốn sổ bằng chữ ký thứ 12",
 "Ván cuối là bản sao tiệm net, có một nhân vật tên Phát đang nhìn lại. Phát phải chơi hết ván và tìm người trực thứ mười hai chưa từng ký. Sáng ra, sổ ghi ca có chữ ký thứ mười ba, nét chữ giống Phát, nhưng ngày ký là ngày mai.", [
 sc("Ván bắt đầu", [(D, "Màn hình tối đi rồi sáng lên. Một bản đồ hiện ra, chính là tiệm net đầu hẻm Gò Vấp, đủ cả quầy, dãy máy, ghế chú Tư ngủ.")],
    "Close shot on the monitor", "On the thirteenth monitor a 3D game map shows a detailed replica of the Go Vap internet cafe, tiny counter, rows of tiny computers, a chair, Phat's face reflected faintly", ["phat"], "phong", "am-phu", "Tiny avatars on the game screen shift one step"),
 sc("Nhân vật tên Phát", [(D, "Trong ván có một nhân vật đứng giữa tiệm, tên trên đầu viết Phát. Nó quay lại, nhìn thẳng ra ngoài màn hình, nhìn tôi.")],
    "Close shot", "Phat sits very still in the dim abandoned room while on the monitor a small game character stands in the cafe with its face turned toward the screen, a dark outline of his own shape", ["phat"], "phong", "am-phu"),
 sc("Luật của ván", [(KH, "Chơi hết ván là mình ký xong. Phải tìm người thứ mười hai, rồi gỡ tên bạn khỏi dòng mười ba.")],
    "Over-the-shoulder shot", "Phat reads the chat window beside the game map, the pale reflection of Khach13 faint in the glass beside him, an old keyboard under his hands", ["phat", "khach13"], "phong", "am-phu"),
 sc("Dãy bóng", [(D, "Tôi điều khiển nó đi dọc dãy máy. Mười một ghế có bóng người cúi gõ phím, ghế mười hai để trống.")],
    "Close shot on the monitor", "Phat's hands on the keyboard steer the small game character between rows of tiny desks where eleven dark silhouettes sit typing and one chair is empty", ["phat"], "phong", "am-phu"),
 sc("Anh Duy giữ điện", [(DU, "Anh ở ngoài, anh giữ điện. Ván chưa xong thì anh không để máy tắt."), (D, "Giọng anh vọng qua cánh cửa kính, run mà vẫn vững.")],
    "Medium shot through frosted glass", "Duy's blurred silhouette presses against the frosted glass door with a hand holding a power plug firmly in a wall socket, flashlight lying on the floor", ["duy"], "phong", "dem"),
 sc("Sổ trong ván", [(D, "Trong ván, quầy có cuốn sổ bìa đỏ. Tôi mở ra. Mười một chữ ký sáng lên, dòng mười hai trống, dòng mười ba hiện chữ Phát bằng chì.")],
    "Close shot on the monitor", "On the monitor the game ledger opens, eleven glowing signatures, a blank twelfth row, and a faint pencil name on the thirteenth, Phat's reflection tight-lipped", ["phat"], "phong", "am-phu", "The pencil name on the thirteenth line fades in and out"),
 sc("Khôi quay lại", [(D, "Ghế mười hai quay lại. Một chàng trai mặc áo đồng phục tiệm cũ, mặt trẻ, mắt đỏ hoe."), (KH, "Mình là Khôi. Chín năm nay mình sợ cầm bút.")],
    "Medium shot", "Khach13 in a faded dark-blue staff polo turns on his chair at the twelfth desk to face Phat, sunken red-rimmed eyes, thin pale hands on the keyboard, blue glow on his skin", ["khach13", "phat"], "phong", "am-phu"),
 sc("Vì sao sợ", [(KH, "Ký xong là mình thành người trực mãi mãi. Mấy người trước cũng sợ, nên họ ký thay nhau, mỗi người mười ba đêm.")],
    "Close shot", "Khach13 stares at the red ledger on his lap with trembling fingers, the faint ghost of eleven other shapes behind him fading into the dust", ["khach13"], "phong", "hoi-tuong"),
 sc("Phát nói", [(PH, "Ký đi anh Khôi. Em ở đây tới khi anh ký xong. Em trả lời đến cùng, đúng luật."), (D, "Tôi nói, giọng khàn hẳn đi.")],
    "Medium two-shot", "Phat leans toward Khach13 across the narrow gap between two desks, offering a plastic pen on a string with an open palm, both faces lit blue", ["phat", "khach13"], "phong", "am-phu"),
 sc("Chữ ký", [(D, "Khôi cầm cây bút. Nét chữ run run chạy trên dòng mười hai, từng nét rõ dần, như đang viết bằng mực thật.")],
    "Extreme close shot on the hand", "Khach13's pale hand writes a signature on the blank twelfth line of the red ledger with the plastic pen, the ink dark and wet", ["khach13"], "phong", "am-phu", "The ink on the line spreads and darkens as if just written"),
 sc("Hết ván", [(D, "Màn hình trắng xóa. Quạt máy mười ba chậm dần rồi tắt. Mười hai bóng người trong ván đứng dậy, cúi chào, rồi biến mất.")],
    "Wide shot", "The thirteenth monitor turns bright white and the room goes still, twelve faint silhouettes at the desks rise and bow in a pale light, Phat small in the middle", ["phat", "khach13"], "phong", "am-ap", "The white light on the monitor fades slowly to ordinary grey"),
 sc("Rạng sáng ở cầu", [(D, "Năm giờ, tôi và anh Duy ghé Cầu Sài Gòn. Mười một chiếc điện thoại trên lan can cùng tắt màn hình, rồi từ từ biến mất.")],
    "Wide shot", "Phat and Duy stand on the Saigon Bridge walkway at first grey dawn watching the last of eleven phones on the railing go dark, river mist turning gold", ["phat", "duy"], "cau", "am-ap"),
 sc("Về tiệm", [(D, "Sáu giờ, về tới tiệm. Chú Tư đã dậy, mở sẵn cuốn sổ, tay run."), (TUU, "Con xem đi. Dòng mười hai có chữ rồi.")],
    "Medium two-shot", "Tu stands at the counter holding the open red ledger toward Phat in morning light, Na watching from the back door with her milk tea", ["tu", "phat", "na"], "tiem", "am-ap"),
 sc("Chữ ký thứ mười ba", [(D, "Dòng mười hai có chữ ký của Khôi. Nhưng dòng mười ba cũng có một chữ ký mới, mực còn ướt, nét giống hệt chữ tôi.")],
    "Extreme close shot", "Phat's finger beside the thirteenth ruled line of the ledger where a wet fresh signature in his own slanted handwriting is visible, the pencil mark gone", ["phat"], "tiem", "am-phu", "A drop of ink slowly slides down the last stroke of the signature"),
 sc("Ngày mai", [(D, "Tôi nhìn ngày ký bên cạnh: ngày mai. Sau lưng tôi, máy mười ba vừa bật lên, một dòng chữ đang gõ dở."), (KH, "Phát ơi, hẹn mai nha...")],
    "Wide shot down the cafe", "Phat stands with the open ledger in the grey morning while at the far end the thirteenth monitor lights up blue by itself with a half typed message, Tu and Na frozen near the counter", ["phat", "tu", "na"], "tiem", "am-phu", "The far monitor lights up and the cursor starts blinking"),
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
    posts.append({"arc": arc, "youtube": {"title": yt_title + " | Truyện ma tiệm net", "text": yt_text + "\n\nNếu là bạn, bạn có trả lời tin nhắn ấy không?"},
                  "scenes": out, "khung_dong": 8})

story = {
    "series": "may-so-13", "name": "Máy Số Mười Ba",
    "niche": "Chuyện ma tiệm net đêm kể bằng log, tin nhắn và sổ ghi ca",
    "thu_nghiem": True,
    "title": "Máy số 13 tự bật lúc 3 giờ 13, màn hình gõ dở tên tôi",
    "title_highlight": "gõ dở tên tôi",
    "summary": "Phát nhận ca đêm ở tiệm net đầu hẻm Gò Vấp. Lúc ba giờ mười ba, máy số mười ba tự bật và gõ dở một tin nhắn gọi tên anh. Muốn thoát khỏi cuốn sổ ghi ca, anh phải chơi hết ván và tìm người trực thứ mười hai chưa từng ký.",
    "rules": ["Sau ba giờ sáng đừng ngồi máy số mười ba.",
              "Máy mười ba tự bật thì đừng tắt, cứ để nó chơi hết ván.",
              "Ai trả lời tin nhắn của khách mười ba thì phải trả lời đến cùng."],
    "cover": {"characters": ["phat", "khach13"], "location": "tiem", "mood": "am-phu",
              "action": "Seen from the dark aisle of the small internet cafe, Phat stands in the foreground looking at the last desk where the thirteenth monitor glows cold blue and a pale young figure Khach13 sits typing with his back half turned"},
    "characters": [PHAT, TU, NA, DUY, KHACH], "locations": LOC, "posts": posts,
}
json.dump(story, open("stories/may-so-13.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
os.makedirs("stories/may-so-13/giong", exist_ok=True)
json.dump(giong, open("stories/may-so-13/giong.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for i, text in enumerate(dialogues, 1):
    with open(f"stories/may-so-13/giong/dialogue-{i}.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(re.sub("[“”\"]", "", text))
with open("stories/may-so-13/giong/hook-may13.txt", "w", encoding="utf-8", newline="\n") as f:
    f.write("Kiểu hook: 6 (tin nhắn gõ dở gửi cho chính người kể) + 2 (mốc 3:13)\n"
            "Chữ hook, mỗi dòng tối đa 40 ký tự:\n3 GIỜ 13 PHÚT.\nMÁY SỐ 13 TỰ BẬT\nTIN NHẮN GÕ DỞ GỬI CHO TÔI\nTÔI CHƯA KỂ TÊN CHO AI.\n"
            "Lời mở: Màn hình máy số mười ba tự bật. Trên đó đang gõ dở một tin nhắn gửi cho tôi. Mà tôi chưa kể tên mình cho ai trong tiệm này.\n"
            "Tin nhắn gõ từng ký tự trên hình: Phát ơi, ra cầu đi, mình đang đợi rùi...\n")
print("ghi xong", sum(len(p["scenes"]) for p in posts), "canh")
for p in posts:
    t = " ".join(s["voiceover"] for s in p["scenes"])
    print(len(p["scenes"]), "canh", len(t), "ky tu", len(t.split()), "tu", max(len(s["voiceover"].split()) for s in p["scenes"]), "max tu/canh")
