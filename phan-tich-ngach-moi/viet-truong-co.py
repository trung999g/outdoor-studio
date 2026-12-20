"""Viết stories/truong-co.json: lời đồn trường học Sài Gòn, giấu tên trường, chỉ nói là đồn. Nguồn: phan-tich-ngach-moi/nguon-truong-co.md."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from studio import voice  # noqa: E402

BV = {"id": "bv", "name": "Chú Sáu", "age": 58, "role": "Bảo vệ trường", "que_quan": "Long An, miền Nam",
      "face": "a weathered square face, deep smile lines, small calm eyes, thick short grey eyebrows, a flat nose",
      "hair": "short grey hair cut very close, a receding hairline",
      "outfit": "a pale blue short-sleeve security uniform shirt with dark navy trousers and a dark cap, black shoes",
      "signature_prop": "a heavy ring of keys clipped to his belt",
      "voice": "Nam Nam Bộ, 55-60 tuổi, trầm, chậm, hay cười"}
GV = {"id": "gv", "name": "Cô Thu", "age": 43, "role": "Giáo viên ở lại trực", "que_quan": "Sài Gòn, miền Nam",
      "face": "an oval face, gentle dark eyes, thin straight eyebrows, a small mole near the right corner of the mouth",
      "hair": "shoulder-length black hair tied back in a low ponytail",
      "outfit": "a long cream silk ao dai with a thin green pattern over white trousers, flat shoes",
      "signature_prop": "a pair of thin gold-rimmed glasses on a chain around her neck",
      "voice": "Nữ Nam Bộ, 40-45 tuổi, ấm, điềm tĩnh"}
GIONG = {"ke": {"giong": voice.NARRATOR, "tuoi": 30, "vai": "người kể lại lời đồn"},
         "bv": {"giong": "Quang Toan - Deep Vietnamese Storyteller", "tuoi": 58, "vai": "chú Sáu bảo vệ, trầm, chậm, hay cười"},
         "gv": {"giong": "Lam Thanh", "tuoi": 43, "vai": "cô Thu, ấm, điềm tĩnh, hơi sợ"},
         "chi": {"giong": "Ngoc Anh", "tuoi": 22, "vai": "chị khóa trên dặn lại, thì thầm"}}
PLACES = [
    {"id": "san", "name": "Sân trường cổ", "look": "the courtyard of an old French-colonial school at dusk, a long two-storey yellow building with green shutters and a covered walkway, a tall slender clock tower with a pitched roof rising above the roof line with a blank clock face, old flame trees, a paved yard, no people, no writing anywhere"},
    {"id": "hanh", "name": "Hành lang dài", "look": "a long old school corridor at night, tall arched windows on the left letting in blue moonlight, a row of closed classroom doors with fan-shaped glass above them on the right, patterned cement floor tiles, one dim ceiling light, no writing anywhere"},
    {"id": "loi", "name": "Lối đi giữa hai dãy", "look": "a covered passage between two old school blocks at dusk, a concrete staircase going up on each side, stained yellow walls, one bare bulb, dead leaves on the floor, no writing anywhere"},
    {"id": "phong", "name": "Căn phòng khóa", "look": "the doorway of a locked ground-floor room of an old school at night, a heavy wooden door with a big padlock, a small glass panel above it through which a faint grey light shows an iron bed with neatly folded blankets, a bookshelf and thick dust, wire mesh across the ceiling, no writing anywhere"},
    {"id": "cong", "name": "Chòi bảo vệ", "look": "the small guard booth beside the iron gate of an old school at dusk, a wooden desk with a thermos and a small incense holder, a dim yellow lamp, the dark school yard beyond the gate, no writing anywhere"}]


def s(title, camera, action, people, place, motion, move, mood, doc):
    return {"title": title, "voiceover": " ".join(voice.spoken(text) for _, text in doc), "camera": camera, "action": action,
            "characters": people, "location": place, "mood": mood, "motion": motion, "may_quay": move, "doc": [list(line) for line in doc]}


EP1 = [
    s("Camera hành lang", "Static high angle security-camera view", "A grainy green-grey night-vision security camera view down the long school corridor, at the far end a small distant figure in a purple ao dai standing still facing the camera, no one else", [], "hanh",
      ["The figure at the far end slowly turns its head toward the camera", "The picture shakes once and the figure is a little closer"], "dung-yen", "dem",
      [("ke", "[whispers] Hai mươi hai giờ mười lăm, camera hành lang quay được một bóng áo dài tím. [calm] Đoạn ghi hình đó tôi chưa từng thấy. Nhưng cả trường kể lại như đã xem.")]),
    s("Ngôi trường cũ", "Wide shot", "The old French-colonial school courtyard at dusk with the slender clock tower rising above the yellow building, a few girls in white ao dai crossing the yard seen only from far behind", [], "san",
      ["The girls walk across the yard toward the covered walkway", "The last light fades on the clock tower and one window lights up"], "keo-ra", "hoi-tuong",
      [("ke", "[calm] Một ngôi trường nữ sinh lâu đời giữa trung tâm thành phố, tà áo dài trắng và một tháp đồng hồ trên mái. [curious] Tên trường tôi xin giấu. Ai nhận ra, cứ tự đoán.")]),
    s("Áo dài tím", "Low angle shot", "The slender clock tower at dusk with a faint figure in a purple ao dai standing at the small window just under the clock face, the tower door at its foot padlocked", [], "san",
      ["The figure at the tower window raises one hand slowly", "The mist rises around the base of the tower and hides the padlocked door"], "day-vao", "am-phu",
      [("ke", "[mysterious] Người ta đồn trên tháp đồng hồ có bóng một cô gái mặc áo dài tím. [slowly] Cửa tháp luôn khóa, học sinh không được lên.")]),
    s("Chú bảo vệ nói", "Medium shot", "Chu Sau the guard sits in the guard booth beside the gate at dusk with a thermos in front of him, smiling and shaking his head while glancing up toward the dark clock tower beyond the gate", ["bv"], "cong",
      ["He pours tea from the thermos and smiles at the viewer", "His eyes lift toward the tower outside and he stops smiling for a moment"], "dung-yen", "am-ap",
      [("bv", "[amused] Đồn từ hồi nào tới giờ. Chú trực mấy chục năm, chú có thấy gì đâu."), ("ke", "[amused] Chú nói vậy, rồi vẫn liếc lên tháp.")]),
    s("Tiếng trong lớp trống", "Medium shot", "The long dark corridor with closed classroom doors, faint blue light from the doors' glass fans, no people, a hint of mist along the floor", [], "hanh",
      ["The fan glass above one door brightens for a moment and then goes dark", "A door at the end of the corridor opens a hand's width and closes slowly"], "day-vao", "am-phu",
      [("ke", "[whispers] Người ta còn đồn có tiếng nói chuyện trong phòng học trống, và tiếng ngân nga trong nhà vệ sinh không một bóng người.")]),
    s("Lời dặn truyền miệng", "Medium wide shot", "The covered passage between two blocks at dusk with a staircase on each side, a young woman in a white ao dai seen only from behind at the foot of the left staircase speaking low to a smaller girl in white ao dai also seen only from behind", [], "loi",
      ["The older girl raises two fingers close to the smaller girl's shoulder", "The smaller girl nods and both walk quickly out of the passage"], "dung-yen", "hoi-tuong",
      [("ke", "[serious] Giữa hai dãy phòng có một lời dặn truyền miệng. Chị khóa trên nói:"), ("chi", "[whispers] Chiều tối, nghe ai gọi sau lưng thì đừng đáp, đừng quay lại. Chạy đi.")]),
    s("Tiếng gọi sau lưng", "Medium shot", "Co Thu in her cream ao dai walks alone through the covered passage at dusk carrying a stack of exercise books, her shoulders tense, her face turned slightly as if she hears something behind her", ["gv"], "loi",
      ["She slows down and tightens her hold on the books", "She lowers her head and walks faster without looking back"], "day-vao", "am-phu",
      [("ke", "[tense] Người ta kể có cô giáo ở lại trễ, nghe tiếng gọi tên mình sau lưng, giọng giống hệt đồng nghiệp."), ("gv", "[whispers] Mình không đáp. Mình không quay lại.")]),
    s("Im lặng", "Medium close shot", "Co Thu stops completely still in the passage under the single bare bulb, a faint shadow of someone's head on the wall behind her, no sound at all in the scene", ["gv"], "loi",
      ["The bare bulb flickers once and she does not move", "The shadow on the wall behind her slowly shrinks away"], "dung-yen", "dem",
      [("ke", "[whispers] Tiếng gọi ngừng. [pause] Chỉ còn tiếng tim cô đập, và một chiếc lá khô lăn trên nền.")]),
    s("Bóng ở hai nơi", "Medium wide shot", "A boy in a white school uniform seen from behind at the foot of a staircase looking up while two other students in uniform seen from behind stand at the top landing waving him up, evening light", [], "loi",
      ["The boy puts one foot on the first step and then turns back", "Upstairs the two students freeze as a second figure that looks like the boy appears beside them"], "dung-yen", "am-phu",
      [("ke", "[curious] Một chuyện khác: có học sinh trực nhật buổi sáng được bạn gọi lên lầu. [calm] Cậu xuống rồi. Vậy mà bạn bè lại nói cậu ở trên lầu nô đùa, còn bị thầy phạt.")]),
    s("Nhập hay nhầm", "Medium shot", "The staircase landing seen from below with two students in uniform seen from behind at the top whispering to each other and one figure standing apart in the shadow with head bowed", [], "loi",
      ["The two students lean toward each other and glance at the figure in the shadow", "The figure in the shadow lifts its head and the students step back"], "day-vao", "am-phu",
      [("ke", "[whispers] Có người đồn cậu bị nhập. [doubtful] Có người bảo chỉ là nhầm người. Chỉ biết cậu không bao giờ quay lại dãy phòng đó.")]),
    s("Ba cầu thang", "Wide shot", "The covered passage at night with three concrete staircases going up in a row, a faint blue haze on the steps, no people", [], "loi",
      ["The haze on the steps drifts slowly upward from the first staircase to the third", "The bare bulb at the foot of the middle staircase dims and brightens again"], "keo-ra", "am-phu",
      [("ke", "[serious] Khóa trên dặn: ba cầu thang của dãy ấy, đừng đi từ sáu giờ chiều tới bảy giờ sáng, và cả buổi trưa. [doubtful] Lý do họ nói: dễ nhìn thấy những thứ không có.")]),
    s("Chưa ai chứng minh", "Medium shot", "The guard Chu Sau stands at the gate of the school at night with the ring of keys in his hand looking back at the dark courtyard, the clock tower faint behind him", ["bv"], "cong",
      ["He turns the keys once in his hand and exhales", "He pulls the iron gate closed and the clock tower lights a faint window behind him"], "dung-yen", "hoi-tuong",
      [("ke", "[calm] Chưa ai đưa ra được bằng chứng. Nhà trường cũng chưa từng nói gì. [thoughtful] Chỉ biết lời đồn nào cũng có một nơi bị khóa.")]),
    s("Còn ai dặn bạn", "Medium close shot", "The padlocked door at the foot of the clock tower in blue dusk with a single purple ao dai sleeve edge barely visible at the edge of the doorway, no face", [], "san",
      ["The edge of the purple sleeve withdraws slowly out of sight", "The padlock on the door swings a little on its own"], "day-vao", "am-phu",
      [("ke", "[whispers] Nếu bạn từng học ở một ngôi trường có tháp đồng hồ, bạn có nhớ ai dặn đừng quay lại không? [curious] Phần sau là căn phòng khóa.")]),
]
EP2 = [
    s("Cửa chưa ai thấy mở", "Close shot", "The padlocked wooden door of a ground-floor room at night in blue light, the big padlock in sharp focus, a pale grey glow through the small glass panel above it, no people", [], "phong",
      ["The grey glow in the glass panel flickers once", "A thin line of dust falls from the top of the door frame"], "day-vao", "am-phu",
      [("ke", "[whispers] Có một căn phòng ở tầng trệt, cửa khóa quanh năm. Ai cũng biết, chẳng ai dám hỏi.")]),
    s("Trường danh tiếng", "Wide shot", "A large old school building at night in a city center with long covered corridors and tall trees, a few lit windows on the upper floor and the ground-floor corridor dark, no people", [], "hanh",
      ["Mist moves along the ground-floor corridor", "One window on the upper floor goes dark"], "keo-ra", "dem",
      [("ke", "[calm] Một ngôi trường danh tiếng khác ở khu trung tâm. Tên trường tôi cũng xin giấu. [curious] Học sinh kể: bên trong có giường, chăn xếp gọn, giá sách và bụi dày.")]),
    s("Mái lưới", "Close shot through the glass panel", "Through the small glass panel of the locked door a dim room is visible with an iron bed with neatly folded blankets, a bookshelf, thick dust over everything and wire mesh across the ceiling, no people", [], "phong",
      ["A thread of dust drifts through the grey light inside the room", "The folded blanket on the bed settles very slightly as if someone had just left it"], "dung-yen", "am-phu",
      [("ke", "[mysterious] Người ta kể trần phòng là mái lưới, bụi phủ dày, không một dấu chân. [slowly] Ai từng ghé mắt nhìn vào cũng nói như thế.")]),
    s("Chú bảo vệ cười", "Medium shot", "Chu Sau the guard in the guard booth at dusk with a small incense holder beside the thermos on the desk, shaking his head and smiling at the viewer", ["bv"], "cong",
      ["He waves a hand dismissively and chuckles", "He glances at the incense holder and quietly turns it a little on the desk"], "dung-yen", "am-ap",
      [("bv", "[calm] Mấy đứa nhỏ đồn thôi. Chú trực bao năm, chú có thấy gì đâu."), ("ke", "[whispers] Vậy mà người ta lại đồn ngày nào chú cũng thắp nhang.")]),
    s("Một cách giải thích khác", "Medium close shot", "The padlocked door in daylight now with warm light, an ordinary wooden desk and filing cabinet faintly visible through the glass panel instead of the bed, no people", [], "phong",
      ["Daylight moves across the glass panel and the desk comes into focus", "The dust on the desk shows a long old fingerprint"], "dung-yen", "am-ap",
      [("ke", "[calm] Một học sinh khác kể thẳng: đó chỉ là phòng làm việc cũ của một thầy cô đã nghỉ hưu, đồ đạc còn nguyên, chật quá nên không làm lớp học được.")]),
    s("Tiếng hát dãy C", "Medium wide shot", "Co Thu in her cream ao dai alone in the dark corridor at night with a flashlight, her face turned toward a far door, listening with a worried look", ["gv"], "hanh",
      ["She lifts the flashlight toward the far door and the beam shakes", "She presses her free hand to her chest and steps back"], "day-vao", "am-phu",
      [("ke", "[whispers] Người ta kể còn có tiếng hát và tiếng la ở dãy C, từ khoảng mười một giờ đêm tới ba giờ sáng. [tense] Có cô giáo trực đêm nghe mà không dám bước tiếp.")]),
    s("Phòng sáng đèn", "Wide shot", "The dark long corridor with one distant classroom brightly lit and a silhouette standing in its doorway looking back toward the viewer, no face visible", [], "hanh",
      ["The silhouette in the lit doorway tilts its head slowly", "The light in the room goes out and the doorway is empty"], "dung-yen", "dem",
      [("ke", "[tense] Ở dãy F, có phòng sáng đèn, và ai đó đứng trong đó nhìn lại. [slowly] Người đồn không nói rõ là ai.")]),
    s("Bóng trắng", "Medium shot", "A pale white figure floating a little above the floor at the end of the dark corridor at midnight, soft mist around it, seen from behind so no face is visible", [], "hanh",
      ["The white figure drifts slowly sideways along the wall", "The mist thickens and the figure thins into the moonlight from the arched window"], "keo-ra", "am-phu",
      [("ke", "[whispers] Giữa đêm, một bóng trắng lững lờ ở hành lang. [calm] Người bán hàng rong trước cổng nghe đủ thứ chuyện, nhưng chưa từng thấy gì.")]),
    s("Mảnh đất cũ", "Wide shot", "The old school building seen from across the street at dusk with the big trees at the gate and a small funeral-parlour-style shop across the road with lights off, no people, no writing anywhere", [], "san",
      ["The streetlight in front of the gate flickers on", "Mist crosses the road between the school and the dark shop"], "sang-trai", "hoi-tuong",
      [("ke", "[serious] Người dân quanh đó kể mảnh đất từng là nghĩa địa. Năm 1945 đến 1946, trường đóng cửa, được dùng làm nơi giam giữ và bệnh xá. [doubtful] Nguồn chỉ là lời kể truyền miệng.")]),
    s("Điều bịa đặt", "Medium shot", "A newspaper page lying under a desk lamp on a plain table with one sentence lightly underlined in red, a hand holding a pencil above it, no faces", [], "cong",
      ["The red pencil circles the underlined sentence once", "The hand lays the pencil down and smooths the newspaper page"], "day-vao", "dem",
      [("ke", "[firm] Có chi tiết bài báo gọi thẳng là bịa đặt: chuyện thầy hiệu trưởng phải thắp nhang cúng bái. [calm] Và bài báo kết luận: trường không có ma, nhiều chuyện bị thổi phồng.")]),
    s("Vì sao lan nhanh", "Medium shot", "Several students in white uniform seen only from behind sitting close together on the steps of the school at dusk whispering, a lit phone screen glowing between two of them, no faces", [], "san",
      ["One student leans in closer to the others in the phone light", "The group huddles tighter as the light flickers"], "dung-yen", "hoi-tuong",
      [("ke", "[thoughtful] Vì sao chuyện nào cũng có một căn phòng khóa? Có lẽ vì ai cũng tò mò thứ mình không được bước vào.")]),
    s("Thứ ám trường", "Close shot", "The padlocked wooden door at night in blue light with the glass panel dark, a long shadow of a person standing in front of it cast on the door by an unseen light behind the viewer", [], "phong",
      ["The shadow on the door slowly turns its head toward the viewer", "The light behind the viewer dims and the shadow fades into the dark door"], "day-vao", "am-phu",
      [("ke", "[softly] Có thể thứ ám ngôi trường không nằm trong căn phòng khóa. [ominous] Mà nằm trong câu chuyện mà chính chúng ta cứ kể lại.")]),
]
POSTS = [
    {"arc": "Bài 1: Tháp đồng hồ", "youtube": {"title": "Cô gái áo dài tím ở tháp đồng hồ: lời đồn một ngôi trường cũ | Phần 1",
     "text": "Một ngôi trường nữ sinh lâu đời, một tháp đồng hồ luôn khóa, và những điều dặn truyền miệng: nghe ai gọi sau lưng thì đừng đáp. Tất cả chỉ là lời đồn, tôi giấu tên trường để bạn tự đoán.\\n\\nTrường bạn từng học có chuyện gì như vậy không?"}, "scenes": EP1},
    {"arc": "Bài 2: Căn phòng khóa", "youtube": {"title": "Căn phòng khóa quanh năm ở trường danh tiếng: thật hay chỉ là lời đồn? | Phần cuối",
     "text": "Bên trong có giường, chăn xếp gọn, giá sách và bụi dày, người ta kể vậy. Chú bảo vệ nói vô căn cứ, một học sinh nói chỉ là phòng làm việc cũ. Tôi kể cả hai phía và giấu tên trường.\\n\\nBạn tin điều nào?"}, "scenes": EP2}]
data = {"series": "truong-co", "name": "Trường Cũ Có Chuyện", "niche": "Tâm linh trường học Sài Gòn", "chuyen_dong": "phim",
        "title": "Tháp đồng hồ và căn phòng khóa: trường cũ có gì đáng đồn?", "title_highlight": "căn phòng khóa",
        "summary": "Hai cụm lời đồn học đường ở Sài Gòn, giấu tên trường: cô gái áo dài tím ở tháp đồng hồ và căn phòng khóa quanh năm. Mọi chi tiết đều là lời đồn, có kể cả phía phủ nhận.",
        "rules": ["Mọi chi tiết đều là lời đồn, nói rõ ai kể, không khẳng định là thật.", "Giấu tên trường, chỉ để lộ những chi tiết có trong chính lời đồn.",
                  "Học sinh chỉ xuất hiện từ phía sau, không hại, không mặt.", "Không nêu tên người thật, không nạn nhân, không vụ án, không tự tử, không bạo lực.",
                  "Chi tiết nguồn gọi là bịa đặt hoặc bị phủ nhận thì nói rõ là bịa hoặc bị phủ nhận."],
        "cover": {"characters": ["gv"], "location": "loi", "mood": "am-phu",
                  "action": "Co Thu stands close in the foreground at dusk in the covered passage looking back over her shoulder toward the viewer with a worried face, behind her the clock tower of the old school rises above the roof and a faint figure in a purple ao dai stands in its small window"},
        "characters": [BV, GV], "locations": PLACES, "giong": GIONG, "posts": POSTS}
Path("stories/truong-co.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
