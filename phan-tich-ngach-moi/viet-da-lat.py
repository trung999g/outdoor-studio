"""Ghi stories/da-lat-so-khach.json va stories/da-lat-so-khach/giong.json (phim dai Da Lat: homestay Doi Thong).
Chay o thu muc goc du an: PYTHONPATH=. python phan-tich-ngach-moi/viet-da-lat.py"""
import json, os

THU = {"id": "thu", "name": "Thu", "age": 27, "role": "Nhân vật chính, nhiếp ảnh gia tự do, lên Đà Lạt tìm em gái mất tích",
       "que_quan": "Hải Phòng, miền Bắc",
       "face": "slim oval face, calm dark eyes with a slightly tired look, straight eyebrows, a small straight nose, a faint beauty mark under the left eye",
       "hair": "shoulder-length straight black hair, loosely tucked behind the ears",
       "outfit": "a dark green padded jacket over a grey sweater, black trousers, brown hiking boots",
       "signature_prop": "an old black film camera hanging from a worn leather strap around the neck",
       "voice": "Nữ miền Bắc (Hải Phòng), 25-30 tuổi, giọng trầm vừa, kiềm nén, nhịp chắc"}
LANH = {"id": "lanh", "name": "Bà Lành", "age": 68, "role": "Chủ homestay Đồi Thông Một, góa chồng, ở Đà Lạt bốn mươi năm",
        "que_quan": "Hà Nội, miền Bắc",
        "face": "narrow elegant face with fine deep wrinkles, sharp but sorrowful dark eyes, a straight nose, thin firm lips, high forehead",
        "hair": "silver hair pulled back in a tight low bun with a small wooden hairpin",
        "outfit": "a heavy dark maroon hand-knitted cardigan over a cream blouse, long dark skirt, thick wool socks",
        "signature_prop": "an old fountain pen on a thin chain around the neck",
        "voice": "Nữ miền Bắc (Hà Nội), 65-70 tuổi, giọng cũ kỹ, chậm, trang trọng"}
TINH = {"id": "tinh", "name": "Chú Tình", "age": 54, "role": "Người làm vườn và trông nhà của homestay, lớn lên ở Đà Lạt",
        "que_quan": "Lâm Đồng (Đà Lạt), giọng miền Nam",
        "face": "weathered tanned square face, deep set kind eyes, a short grey stubble, a crooked nose that was once broken",
        "hair": "short greying hair under a faded brown woollen cap",
        "outfit": "a dirty olive field jacket, rolled-up dark trousers, black rubber boots with soil on them",
        "signature_prop": "a rusty garden shears tucked into the belt",
        "voice": "Nam miền Nam, 50-55 tuổi, giọng trầm khàn, ít lời, nói chậm"}
MINH = {"id": "minh", "name": "Minh", "age": 30, "role": "Khách trọ phòng bên, người quay phim du lịch",
        "que_quan": "Sài Gòn, miền Nam",
        "face": "round friendly face, bright curious eyes, a light moustache, a boyish grin, a small stud earring in the left ear",
        "hair": "tousled medium-length dark brown hair",
        "outfit": "a bright orange windbreaker, black cargo trousers, white sneakers, a black beanie in the pocket",
        "signature_prop": "a small action camera on a chest mount",
        "voice": "Nam miền Nam (Sài Gòn), 28-32 tuổi, giọng nhanh, vui, sợ thì nói lắp"}
HA = {"id": "ha", "name": "Hà", "age": 24, "role": "Em gái Thu, mất tích trong sương ở Đà Lạt ba năm trước",
      "que_quan": "Hải Phòng, miền Bắc",
      "face": "soft round face, big gentle dark eyes, thin brows, a small dimple on the left cheek, pale lips",
      "hair": "long wavy black hair with a faded red hair clip on the right side",
      "outfit": "a bright red wool coat with big buttons over a white dress, white canvas shoes soaked with dew",
      "signature_prop": "a small red notebook held against the chest",
      "voice": "Nữ miền Bắc (Hải Phòng), 22-26 tuổi, giọng nhẹ, trẻ, mỏng, khác Thu"}

LOC = [
    {"id": "homestay", "name": "Sân homestay Đồi Thông Một", "look": "the front yard of an old wooden two-storey hillside homestay in Da Lat, a gravel path, tall pine trees around, a lantern at the porch, a low wall of stones, thick white mist rolling in from the hill"},
    {"id": "sanh", "name": "Phòng khách có cuốn sổ khách", "look": "a cosy wooden homestay lobby with a stone fireplace, a reception desk holding a thick old leather guest book and a brass lamp, rattan chairs, pinewood walls, a big window onto the misty yard"},
    {"id": "phong3", "name": "Phòng số ba", "look": "a small wooden guest room with a single bed under wool blankets, a desk by a window onto fog and pine trees, a warm bedside lamp, an old key with a wooden tag on the door"},
    {"id": "phong7", "name": "Phòng số bảy", "look": "a sealed-up guest room kept exactly as left: a neat bed, a red suitcase, a dusty window sill lined with many old tea cups with paper tags, a wooden chair by the window, cold blue light"},
    {"id": "bep", "name": "Bếp ấm", "look": "a warm old wooden kitchen with a wood stove, a copper kettle, hanging dried artichoke flowers and onions, a heavy wooden table with benches, steamy window"},
    {"id": "hanhlang", "name": "Hành lang gỗ tầng hai", "look": "a long wooden upstairs corridor with numbered doors, a window at the end onto the foggy yard, one dim yellow lamp, creaking floorboards, a faded carpet runner"},
    {"id": "duongdoi", "name": "Đường đèo và đồi thông", "look": "a narrow winding mountain road lined with pine trees in Da Lat at night, thin mist, a lone bus light in the distance, damp dark asphalt and a roadside signpost"},
    {"id": "dacbiet", "name": "Sương lúc ba giờ", "look": "the same homestay yard at 3 a.m. completely swallowed by milky white fog, pine trunks as dark shadows, the porch lantern a blurred warm glow, an unnatural silence"},
]

D, T, M, L, H_, N = "dan", "thu", "minh", "lanh", "tinh", "ha"


def sc(title, segs, camera, action, chars, loc, mood, motion=""):
    return dict(title=title, segs=segs, camera=camera, action=action, chars=chars, loc=loc, mood=mood, motion=motion)


CH = []
CH.append(("Bài 1: Cuốn sổ khách", "Homestay Đà Lạt có cuốn sổ khách ghi tên người chưa đến",
 "Thu lên Đà Lạt tìm em gái đã mất tích ba năm. Ở homestay Đồi Thông Một, cô thấy tên mình trong cuốn sổ khách, viết từ trước khi cô đặt phòng.", [
 sc("Chuyến xe đêm", [(D, "Thu lên Đà Lạt bằng chuyến xe đêm, vali đựng máy ảnh và tấm hình em gái cô giữ ba năm nay. Cô chưa nói với ai mình lên đây để tìm Hà.")], "Medium shot inside a night bus", "Thu leans her head on the bus window holding a small photo of Ha, pine trees and mist passing outside", ["thu"], "duongdoi", "dem"),
 sc("Đồi Thông Một", [(D, "Homestay nằm lưng chừng đồi, đèn hiên vàng nhòe trong sương. Bà chủ đứng sẵn ở cổng, như đã đợi cô từ rất lâu.")], "Wide shot at the gate", "Ba Lanh waits at the wooden gate of the homestay with a lantern while Thu arrives with her suitcase through the mist", ["thu", "lanh"], "homestay", "dem"),
 sc("Ba điều của bà", [(L, "Nhà bà có ba điều. Ba giờ sáng đừng nhận trà. Đừng gọi tên mình ngoài sân. Và đừng viết tên ai vào sổ khách.")], "Medium close shot", "Ba Lanh stands in the lobby counting three fingers while Thu listens with the guest book on the desk between them", ["thu", "lanh"], "sanh", "am-phu"),
 sc("Chú Tình", [(D, "Chú Tình, người trông vườn, xách vali cho cô. Ông nói rất nhỏ:"), (H_, "Cô ở lâu thì nhớ đóng cửa sổ khi sương xuống. Sương ở đây hay nghe lén.")], "Medium two-shot on the porch", "Chu Tinh carries Thu's suitcase up the steps and warns her quietly, glancing toward the pines", ["thu", "tinh"], "homestay", "dem"),
 sc("Phòng số ba", [(D, "Phòng ba có cửa sổ nhìn ra đồi thông. Thu đặt máy ảnh lên bàn, mở cửa sổ ra một khe, và hơi lạnh Đà Lạt tràn vào như một bàn tay.")], "Medium shot", "Thu opens the window of the small room, fog and pine trees outside, her camera on the desk", ["thu"], "phong3", "am-ap"),
 sc("Cuốn sổ khách", [(D, "Xuống sảnh, Thu viết tên mình vào sổ theo thủ tục. Cô lật ngược mấy trang, và ngón tay dừng lại ở một dòng chữ rất quen.")], "Close shot of the guest book", "Thu flips back pages of the thick old guest book under the brass lamp, her finger stopping on a line of handwriting", ["thu"], "sanh", "am-phu"),
 sc("Nét chữ quen", [(D, "Nét chữ nghiêng, chữ H viết có chân như hồi nhỏ cô vẫn dạy. Dòng ghi: Hà, Hải Phòng, phòng bảy, ngày mười lăm tháng mười hai, ba năm trước.")], "Extreme close shot", "A close view of the book page with Ha's slanted handwriting, her name and room seven, Thu's trembling fingertip beside it", ["thu"], "sanh", "hoi-tuong"),
 sc("Dòng bên cạnh", [(D, "Ngay sát bên, bằng thứ mực đã ngả vàng, có thêm một cái tên nữa. Thu. Không số phòng, không ngày đến. Cô chưa từng đặt chân lên Đà Lạt trước hôm nay.")], "Close shot", "Thu stares at her own name written in yellowed ink beside her sister's name in the guest book, shock on her face", ["thu"], "sanh", "am-phu", "The yellowed ink of her own name seems to darken slowly as if freshly written"),
 sc("Hỏi bà Lành", [(L, "Quyển sổ này ông nhà tôi để lại. Tôi chỉ lau bụi, chưa từng viết gì vào đó."), (D, "Bà nói, mắt nhìn vào lò sưởi, không nhìn vào Thu.")], "Medium two-shot by the fireplace", "Ba Lanh looks into the fireplace flames avoiding Thu's gaze while Thu holds the open book", ["thu", "lanh"], "sanh", "dem"),
 sc("Người khách bên cạnh", [(M, "Em là Minh, quay phim du lịch. Nghe nói nhà này đẹp nhất lúc ba giờ sáng."), (D, "Anh chàng ở phòng bên cạnh cười toe, vừa rót nước nóng.")], "Medium shot", "Minh grins with an action camera on his chest while pouring hot water at the lobby table, Thu in the background", ["thu", "minh"], "sanh", "am-ap"),
 sc("Một lời thú nhận", [(T, "Em gái tôi ở phòng bảy ba năm trước. Từ đó không ai gặp nó nữa."), (D, "Thu nói thẳng, vì cô đã mệt mỏi vì phải giấu.")], "Medium two-shot", "Thu quietly tells Minh while holding a small photo of Ha, Minh's smile falling away by the fireplace", ["thu", "minh"], "sanh", "hoi-tuong"),
 sc("Cánh cửa số bảy", [(D, "Phòng bảy ở cuối hành lang tầng hai. Tay nắm đồng sáng bóng như có người vừa chạm vào, dù mặt sàn trước cửa phủ một lớp bụi mịn.")], "Medium shot down the corridor", "The corridor with a brass door numbered seven at the far end, a clean shining handle against a dusty floor", ["thu"], "hanhlang", "am-phu"),
 sc("Đèn trong phòng không người", [(H_, "Phòng bảy không cho thuê. Mà đêm nào tôi cũng thấy đèn trong đó bật, cô à."), (D, "Chú Tình đứng dưới sân, ngước lên cửa sổ phòng bảy.")], "Wide shot from the yard", "Chu Tinh stands in the dim yard looking up at the lit window of room seven on the second floor", ["tinh"], "homestay", "dem"),
 sc("Hai giờ năm mươi", [(D, "Thu nằm không ngủ. Đồng hồ chỉ hai giờ năm mươi. Sương đã dựa sát vào cửa sổ, trắng như sữa, và trong nhà bỗng không còn tiếng gió.")], "Close shot", "Thu lies awake in bed staring at the window pressed with white fog, a wall clock reading ten to three", ["thu"], "phong3", "am-phu"),
 sc("Ly trà ba giờ", [(D, "Đúng ba giờ có tiếng gõ nhẹ. Ngoài cửa là khay trà atiso còn nóng, và một mảnh giấy bằng nét chữ của Hà:"), (N, "Chị uống đi, nóng đấy.")], "Close shot at the door", "Thu opens her door to find a steaming cup of artichoke tea on a wooden tray with a small handwritten note", ["thu"], "hanhlang", "am-phu", "Steam from the cup curls toward Thu as the note's ink seems wet"),
 ]))
CH.append(("Bài 2: Ly trà ba giờ", "Có tiếng em gái gọi tên tôi ngoài sân lúc ba giờ sáng",
 "Thu không uống ly trà. Ngoài sân, sương đọng lại và có tiếng gọi tên cô bằng giọng Hà. Cô lỡ miệng nói tên mình, và sương bắt đầu vào nhà.", [
 sc("Cô không uống", [(D, "Thu cầm ly trà bước vào nhà tắm. Tay cô run, nhưng cô vẫn đổ hết vào bồn, nhìn thứ nước vàng chảy thành vòng xoáy, rồi mất.")], "Medium shot", "Thu pours the artichoke tea into a washbasin while looking at herself in the mirror, steam rising", ["thu"], "phong3", "am-phu"),
 sc("Sương ngoài cửa sổ", [(D, "Ba giờ năm phút, sân homestay biến mất. Chỉ còn một khoảng trắng đặc, và những thân thông đen đứng trong đó như những người đang chờ.")], "Wide shot from the window", "Thu at the bedroom window looking out at the homestay yard completely swallowed by milky fog, dark pine trunks inside", ["thu"], "dacbiet", "am-phu"),
 sc("Tiếng gọi", [(N, "Chị Thu ơi. Chị Thu ơi. Chị ra đây với em.")], "Close shot on Thu's face", "Thu freezes at the window hearing her sister's voice from the fog, her breath misting the glass", ["thu"], "phong3", "am-phu", "A faint pale shape seems to move behind the glass on the outside"),
 sc("Tiếng gõ của Minh", [(M, "Chị ơi, chị có nghe không? Ngoài sân có người gọi tên chị. Giọng... giọng giống hệt chị.")], "Medium shot in the corridor", "Minh stands in the corridor in his orange jacket, pale, whispering to Thu at her half-open door", ["thu", "minh"], "hanhlang", "dem"),
 sc("Cuối hành lang", [(D, "Cả hai chạy tới cửa sổ cuối hành lang. Dưới sân, chiếc đèn hiên chỉ còn là một đốm vàng mờ, và có bóng người đứng quay lưng về phía họ.")], "Wide shot", "Thu and Minh at the corridor-end window looking down at the foggy yard where a figure in red stands facing away", ["thu", "minh"], "hanhlang", "am-phu"),
 sc("Chiếc áo khoác đỏ", [(D, "Cái bóng khoác chiếc áo đỏ có cúc to, chiếc áo Hà mặc ngày cuối cùng nhắn tin cho Thu. Cô đặt tay lên chốt cửa sổ định mở.")], "Close shot", "Thu's hand on the window latch while down in the yard the figure in a red wool coat slowly raises one hand", ["thu"], "hanhlang", "am-phu"),
 sc("Minh giữ lại", [(M, "Chị đừng ra! Chú Tình nói sương mượn tiếng người thân. Nó biết chị là ai.")], "Medium shot", "Minh grabs Thu's wrist pulling her away from the window with a frightened face", ["thu", "minh"], "hanhlang", "dem"),
 sc("Một câu lỡ lời", [(T, "Hà, chị là Thu đây! Em đứng yên đó, chị xuống ngay!"), (D, "Thu hét xuyên qua kẽ cửa, và sau câu nói ấy, sương ngoài sân bỗng đứng yên.")], "Close shot", "Thu shouts through the opened window slit into the fog, Minh's horrified face behind her", ["thu", "minh"], "hanhlang", "am-phu"),
 sc("Sương vào nhà", [(D, "Nó lan qua khe cửa như dòng sữa đổ, bò lên bậc thang, thấm vào thảm hành lang. Những ngọn đèn vàng lần lượt tối đi.")], "Wide shot", "White fog pours up the staircase and across the corridor carpet, the lamps dimming one by one", ["thu", "minh"], "hanhlang", "am-phu", "The fog crawls along the floorboards toward their feet as the lamps flicker out"),
 sc("Bà Lành xuất hiện", [(L, "Vào bếp, đóng cửa lại, và đừng nhìn vào sương.")], "Medium shot", "Ba Lanh in her maroon cardigan appears at the stairs holding a lantern, calm and stern, beckoning them", ["thu", "minh", "lanh"], "hanhlang", "dem"),
 sc("Bếp ấm", [(D, "Trong bếp, chú Tình nhóm bếp củi, đặt ấm đồng lên. Mùi atiso khô thơm lên làm sương ngoài cửa sổ lùi lại một bước.")], "Medium shot", "The four gather in the warm kitchen around the wood stove, a copper kettle steaming, fog pressing at the window", ["thu", "minh", "lanh", "tinh"], "bep", "am-ap"),
 sc("Điều bà giấu", [(L, "Ba năm trước, em gái con cũng ra sân lúc ba giờ. Cũng gọi tên mình thành tiếng. Rồi nó không về.")], "Close shot", "Ba Lanh speaks quietly by the stove, firelight on her sorrowful face, Thu listening in tears", ["thu", "lanh"], "bep", "hoi-tuong"),
 sc("Một cái tên mỗi mùa lạnh", [(H_, "Mỗi mùa lạnh sương lấy một người. Năm ngoái là một ông khách người Pháp. Năm nay là năm thứ ba mà vẫn chưa đủ.")], "Medium shot", "Chu Tinh tells the story at the kitchen table, turning his woollen cap in his hands, Minh stunned beside him", ["tinh", "minh"], "bep", "dem"),
 sc("Bình minh", [(D, "Gần sáu giờ, sương tan. Trên cỏ trước hiên chỉ còn một hàng vết chân ướt, đi từ bậc thềm ra gốc thông, và không có dấu vết nào quay lại.")], "Wide shot", "Dawn light over the yard with a line of wet footprints on the grass leading from the porch to a pine tree, none returning", ["thu"], "homestay", "hoi-tuong"),
 sc("Chiếc cúc đỏ", [(D, "Dưới gốc thông, Thu nhặt được một chiếc cúc áo to màu đỏ. Về sảnh, cô mở sổ khách, và dưới tên mình có thêm một dòng mới: Thu. Còn hai đêm.")], "Close shot", "Thu holds a big red coat button in her palm at the lobby desk while the guest book shows a fresh line under her name", ["thu"], "sanh", "am-phu", "The fresh ink under her name glistens as if it were still wet"),
 ]))
CH.append(("Bài 3: Phòng số bảy", "Căn phòng ba năm không ai mở, và những ly trà không bao giờ nguội",
 "Thu đòi mở phòng bảy, thấy hàng chục ly trà dán tên khách. Bà Lành thú nhận lời ký năm 1986 và vì sao sương đòi một người mỗi mùa lạnh.", [
 sc("Đếm ngược", [(D, "Còn hai đêm. Thu không còn sợ nữa, chỉ còn một cơn giận lặng lẽ. Cô đứng trước bà Lành, đặt chiếc cúc đỏ lên mặt bàn sổ khách.")], "Medium shot", "Thu places the red button on the reception desk in front of Ba Lanh, her jaw set with determination", ["thu", "lanh"], "sanh", "dem"),
 sc("Xin chìa khóa", [(T, "Bà mở phòng bảy cho con. Con chỉ cần nhìn một lần thôi.")], "Close shot", "Thu looks directly at Ba Lanh across the desk, hand held out for the key", ["thu", "lanh"], "sanh", "dem"),
 sc("Bà đắn đo", [(L, "Không ai mở căn phòng đó từ ngày ông nhà tôi mất. Nhưng con có quyền. Con là người thân của nó.")], "Close shot", "Ba Lanh hesitates, her thumb rubbing the old fountain pen on its chain, firelight flickering on her face", ["lanh"], "sanh", "hoi-tuong"),
 sc("Điều dặn", [(L, "Đừng ngồi xuống chiếc ghế cạnh cửa sổ. Đừng uống bất cứ thứ gì trong đó."), (D, "Bà đặt chìa khóa đồng vào tay cô, lạnh buốt.")], "Close shot of hands", "Ba Lanh presses a cold brass key into Thu's palm, her wrinkled hand trembling", ["thu", "lanh"], "sanh", "am-phu"),
 sc("Cánh cửa mở", [(D, "Cánh cửa mở ra, không một tiếng kẽo kẹt. Trong phòng không hề có mùi ẩm. Chỉ có mùi nước hoa hoa nhài rất nhẹ, mùi Hà vẫn dùng.")], "Medium shot from the doorway", "Thu opens the door of room seven with the key, cold blue light inside, a neat bed and a red suitcase visible", ["thu"], "phong7", "am-phu"),
 sc("Hàng ly trà", [(D, "Trên bậu cửa sổ xếp thẳng hàng hàng chục ly trà sứ. Ly nào cũng dán một mảnh băng giấy ghi tên và ngày, và ly nào cũng còn bốc hơi nóng.")], "Wide shot", "A long row of old porcelain tea cups with paper tags along the window sill of room seven, each with faint steam", ["thu"], "phong7", "am-phu", "Steam rises from every cup and bends toward Thu as she walks closer"),
 sc("Ly của Hà", [(D, "Cô đọc từng mảnh giấy. Cuối hàng là ly có tên Hà, ghi ngày mười lăm tháng mười hai. Hơi nóng từ ly ấy chưa bao giờ tắt.")], "Close shot", "Thu reads the tag on the last cup that says Ha with a date, the cup steaming gently", ["thu"], "phong7", "am-phu"),
 sc("Quyển sổ đỏ", [(D, "Dưới gối là quyển sổ tay bìa đỏ của Hà. Trang cuối còn kẹp một cọng cỏ, nét bút nguệch ngoạc như viết trong bóng tối.")], "Close shot", "Thu holds a small red notebook found under the pillow, a blade of grass pressed between its last pages", ["thu", "ha"], "phong7", "hoi-tuong"),
 sc("Dòng nhật ký", [(N, "Ngày thứ ba. Tôi nghe ông chủ cũ nói chuyện trong sương. Ông bảo cuốn sổ ngoài sảnh không phải để ghi khách. Nó là danh sách.")], "Close shot of the notebook", "Close view of Ha's handwriting in the red notebook, a pencil mark beside the word list underlined twice", ["thu"], "phong7", "hoi-tuong"),
 sc("Đoạn phim của Minh", [(M, "Chị xem này. Em quay camera ngoài sân lúc ba giờ. Cái này không phải sương đâu, chị.")], "Over the shoulder at the camera screen", "Minh shows Thu a screen on his action camera with a line of pale silhouettes standing in the fog facing the house", ["thu", "minh"], "phong7", "am-phu"),
 sc("Lời thú nhận", [(L, "Năm một chín tám sáu bà ốm nặng. Ông nhà tôi đã ký vào sổ để giữ bà sống. Từ đó sương đòi một cái tên mỗi mùa lạnh.")], "Medium shot at the doorway", "Ba Lanh stands at the door of room seven confessing with tears in her eyes, the lantern shaking in her hand", ["lanh", "thu"], "phong7", "hoi-tuong"),
 sc("Chú Tình nói thêm", [(H_, "Không phải bà viết tên khách. Là cuốn sổ tự viết. Nó chọn những người còn đang tìm kiếm, vì người đang tìm thì không chịu rời đi.")], "Medium shot", "Chu Tinh stands beside Ba Lanh in the dim corridor explaining slowly, cap crushed in his hands", ["tinh", "lanh"], "hanhlang", "dem"),
 sc("Người thứ tư", [(T, "Vậy em tôi là người thứ ba, còn tôi là người thứ tư. Bà đã biết từ khi tôi đặt phòng, đúng không?")], "Close shot", "Thu confronts Ba Lanh with controlled fury, tears on her cheek, in the cold blue room", ["thu", "lanh"], "phong7", "dem"),
 sc("Dòng cuối của Hà", [(N, "Tên chỉ gạch được bằng tên của người tự nguyện ở lại thay.")], "Close shot of the notebook", "The last page of the red notebook with a final line of faint pencil handwriting, a blade of grass beside it", ["thu"], "phong7", "hoi-tuong", "The pencil letters seem to glow faintly then fade"),
 sc("Đêm cuối", [(D, "Thu đóng sổ lại và nhìn mọi người. Không ai nói gì. Ngoài cửa sổ, sương đã bắt đầu dựa vào kính, chậm rãi, kiên nhẫn như một vị khách đến sớm.")], "Wide shot", "Thu, Minh, Ba Lanh and Chu Tinh stand silently in room seven while fog presses against the window behind them", ["thu", "minh", "lanh", "tinh"], "phong7", "am-phu"),
 ]))
CH.append(("Bài 4: Gạch tên lúc ba giờ", "Tên gạch được bằng một người chịu ở lại",
 "Đêm cuối, bà Lành tự nguyện ở lại thay Hà. Hà trở về, nhưng cuốn sổ khách vẫn còn một dòng mới.", [
 sc("Hai giờ năm mươi", [(D, "Đêm cuối cùng, cả nhà ngồi dưới hiên. Không ai ngủ. Chú Tình nhóm thêm một đống củi nhỏ, nhưng ngọn lửa cứ nhạt dần như bị thứ gì hút bớt.")], "Wide shot", "Everyone gathered on the porch of the homestay at night around a small fire that is dwindling, mist gathering", ["thu", "minh", "lanh", "tinh"], "homestay", "am-phu"),
 sc("Ly trà trên tay", [(D, "Thu cầm ly trà atiso của chính mình. Lần này cô định uống, để biết thứ nước ấy có vị gì mà Hà đã không bỏ được.")], "Close shot", "Thu holds a cup of artichoke tea in both hands on the porch, steam on her face, deciding", ["thu"], "homestay", "dem"),
 sc("Bà Lành đứng dậy", [(L, "Con không có lỗi. Lỗi của bà thì bà trả."), (D, "Bà cầm cây bút ông chồng để lại, bước ra khỏi hiên.")], "Medium shot", "Ba Lanh rises from her chair and takes the old fountain pen from her neck chain, stepping off the porch", ["lanh", "thu"], "homestay", "hoi-tuong"),
 sc("Thu cản lại", [(T, "Bà ơi, đừng. Con chưa kịp nói với Hà là con xin lỗi."), (D, "Thu nắm lấy cổ tay bà, giọng nghẹn.")], "Close shot", "Thu grips Ba Lanh's wrist, begging with tears, firelight on both faces", ["thu", "lanh"], "homestay", "hoi-tuong"),
 sc("Bốn mươi năm", [(L, "Bà ở đây bốn mươi năm rồi. Sương quen mùi bà. Nó sẽ nhận bà trước cả khi nó nhận ai khác.")], "Medium shot", "Ba Lanh gently pulls her wrist free with a calm smile, the porch lantern glowing behind her", ["lanh", "thu"], "homestay", "hoi-tuong"),
 sc("Ba giờ", [(D, "Ba giờ. Sương xuống như một tấm chăn trắng trải lên sân, nuốt từng thân thông, từng bậc thềm, rồi dừng lại cách hiên đúng ba bước chân.")], "Wide shot", "White fog sweeps over the yard and stops three steps from the porch, the lantern a blur, all faces tense", ["thu", "minh", "tinh"], "dacbiet", "am-phu"),
 sc("Tiếng Hà", [(N, "Chị Thu ơi. Chị đến đón em phải không? Em lạnh quá.")], "Close shot", "Thu hearing her sister's voice from the fog clutching Minh's arm and gasping", ["thu", "minh"], "dacbiet", "am-phu"),
 sc("Bà gọi tên mình", [(L, "Lành đây. Bà Lành đây. Lấy tôi, trả đứa nhỏ lại cho người nhà nó."), (D, "Bà bước ra khỏi hiên, vào giữa khoảng trắng.")], "Wide shot", "Ba Lanh walks alone into the thick fog calling her own name, her lantern a fading glow", ["lanh"], "dacbiet", "am-phu", "Her lantern light shrinks into the white fog as her silhouette fades"),
 sc("Sương cuộn lại", [(D, "Sương cuộn lại quanh bà, nhanh và lặng lẽ. Chú Tình ôm Thu và Minh kéo họ lùi lại. Tiếng bước chân của bà nhỏ dần, rồi không còn nữa.")], "Wide shot", "The fog swirls tightly around a small distant silhouette while Chu Tinh holds Thu and Minh back at the porch steps", ["thu", "minh", "tinh"], "dacbiet", "am-phu"),
 sc("Gạch tên", [(D, "Trong sảnh, cuốn sổ khách tự lật trang. Ngòi bút của ông chủ cũ rạch một đường ngang qua cái tên Hà, mực đen tuôn ra như đang chảy máu.")], "Close shot", "The guest book on the desk flips its pages by itself and the fountain pen strikes a black line through Ha's name", ["thu"], "sanh", "am-phu", "Black ink flows across the page striking a line through the name"),
 sc("Hà trở về", [(D, "Ngoài sân, sương mỏng dần như một tấm màn kéo lên. Có một cô gái áo khoác đỏ ướt sũng đứng ở bậc thềm, tóc rối, tay ôm quyển sổ nhỏ.")], "Wide shot", "As the fog thins, Ha in her red coat soaked with dew stands at the bottom of the porch steps clutching a small notebook", ["ha"], "homestay", "hoi-tuong"),
 sc("Cái ôm", [(N, "Chị ơi, em ngủ lâu quá. Mẹ có khỏe không?"), (D, "Thu chạy xuống ôm em, không nói được lời nào.")], "Close shot", "Thu runs down the steps and hugs Ha tightly, both crying, dawn light just beginning", ["thu", "ha"], "homestay", "hoi-tuong"),
 sc("Chiếc ghế của bà", [(D, "Sáng ra, chiếc ghế cạnh cửa sổ phòng bảy có một người đang ngồi, áo len đỏ sẫm, mắt nhắm, bên cạnh một ly trà bốc hơi, trên môi vẫn còn nụ cười.")], "Medium shot", "Ba Lanh sits peacefully in the wooden chair by the window of room seven with eyes closed and a gentle smile, a steaming cup beside her", ["lanh", "tinh"], "phong7", "am-ap", "Pale morning light brightens on the window and the steam from the cup drifts upward"),
 sc("Xuống đèo", [(D, "Thu, Hà và Minh xuống đèo bằng chuyến xe sớm. Chú Tình đứng ở cổng, cầm đôi kéo cắt cành, không vẫy tay. Ông ở lại trông nhà.")], "Wide shot", "The three sit in a small bus going down the mountain road, Chu Tinh visible alone at the homestay gate behind them", ["thu", "ha", "minh"], "duongdoi", "hoi-tuong"),
 sc("Tin nhắn cuối", [(D, "Đêm ấy ở Hải Phòng, Thu mở ảnh chụp lúc rạng sáng. Sau lưng hai chị em, ở khung cửa sổ tầng hai, có một bóng người áo len sẫm đang nhìn xuống.")], "Close shot of a phone screen", "Thu in a Hai Phong bedroom looks at a phone photo of her and Ha with the homestay behind, a figure in a window", ["thu"], "phong3", "am-phu"),
 sc("Dòng mới trong sổ", [(D, "Điện thoại rung. Một tin nhắn từ homestay Đồi Thông Một: Phòng ba vẫn giữ cho con. Sổ khách có thêm một cái tên mới, và lần này nét chữ rất nhẹ, rất quen.")], "Close shot", "A message glows on Thu's phone as the guest book page is seen in a small image with a new line of handwriting", ["thu"], "phong3", "am-phu", "The phone screen glow trembles and the last line of the message slowly fades"),
 ]))

posts = []
giong = []
for arc, yt_title, yt_text, scenes in CH:
    out, gsegs = [], []
    for no, s in enumerate(scenes, 1):
        vo = " ".join(t if w == D else "“" + t + "”" for w, t in s["segs"])
        for w, t in s["segs"]:
            if gsegs and gsegs[-1][0] == no and gsegs[-1][1] == w:
                gsegs[-1][2] += " " + (t if w == D else "“" + t + "”")
            else:
                gsegs.append([no, w, t if w == D else "“" + t + "”"])
        sce = {"title": s["title"], "voiceover": vo, "camera": s["camera"], "action": s["action"], "characters": s["chars"],
               "location": s["loc"], "mood": s["mood"]}
        if s["motion"]:
            sce["motion"] = s["motion"]
        out.append(sce)
    giong.append(gsegs)
    posts.append({"arc": arc, "youtube": {"title": yt_title + " | Truyện ma Đà Lạt", "text": yt_text + "\n\nNếu là bạn, bạn có uống ly trà lúc ba giờ không?"},
                  "scenes": out, "khung_dong": 8})

story = {
    "series": "da-lat-so-khach", "name": "Homestay Đồi Thông",
    "niche": "Chuyện ma Đà Lạt dàn dựng như phim",
    "thu_nghiem": True,
    "title": "Homestay Đà Lạt có cuốn sổ khách ghi tên người chưa đến",
    "title_highlight": "ghi tên người chưa đến",
    "summary": "Thu lên Đà Lạt tìm em gái mất tích ba năm trước và ở homestay Đồi Thông Một. Trong cuốn sổ khách có tên cô, viết bằng mực ngả vàng từ trước khi cô đặt phòng. Mỗi mùa lạnh, sương lúc ba giờ sáng lấy một cái tên trong sổ.",
    "rules": ["Ba giờ sáng đừng nhận trà, đừng gọi tên mình ngoài sân, đừng viết tên ai vào sổ khách.",
              "Mỗi mùa lạnh sương lấy một người đang đi tìm ai đó; tên người ấy tự hiện trong sổ khách.",
              "Tên chỉ gạch được bằng tên của người tự nguyện ở lại thay."],
    "cover": {"characters": ["thu", "ha"], "location": "sanh", "mood": "am-phu",
              "action": "Thu holds the open thick guest book at the reception desk of the wooden lobby with a brass lamp while behind the big window in the white fog the pale figure of Ha in a red wool coat stands in the yard looking in"},
    "characters": [THU, LANH, TINH, MINH, HA], "locations": LOC, "posts": posts,
}
json.dump(story, open("stories/da-lat-so-khach.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
os.makedirs("stories/da-lat-so-khach", exist_ok=True)
json.dump(giong, open("stories/da-lat-so-khach/giong.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ghi xong", sum(len(p["scenes"]) for p in posts), "canh")
