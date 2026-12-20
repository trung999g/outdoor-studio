"""Viết stories/gach-thap-cham.json (giải mã bí ẩn có thật, nguồn ghi ở phan-tich-ngach-moi/nguon-gach-thap-cham.md). Chạy từ thư mục dự án."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import voice  # noqa: E402
from viet_chung import DESK, KHAI  # noqa: E402

GIONG = {"ke": {"giong": voice.NARRATOR, "tuoi": 34, "vai": "Khải, người kể hồ sơ"}}
PLACES = [
    {"id": "thap", "name": "Cụm tháp gạch", "look": "an ancient Cham brick tower complex at dusk on a low hill: several tall red-brown brick towers with stepped tiers and arched carved niches, a low brick wall, grass and a few frangipani trees, thin mist around the base, no people, no writing anywhere"},
    {"id": "lo", "name": "Lò nung gạch", "look": "a traditional wood-fired brick kiln at night: a large dome of clay and brick with a glowing orange mouth, stacks of unfired red bricks on the left, split firewood on the right, sparks drifting up, no people, no writing anywhere"},
    {"id": "phong", "name": "Bàn mẫu", "look": "a small dim laboratory bench at night: two old red-brown bricks side by side under a bright desk lamp with a magnifier, glass sample vials in a wooden rack, a notebook with blurred lines, no people, no writing anywhere"}]


def s(title, camera, action, people, place, motion, move, mood, doc):
    return {"title": title, "voiceover": " ".join(voice.spoken(text) for _, text in doc), "camera": camera, "action": action,
            "characters": people, "location": place, "mood": mood, "motion": motion, "may_quay": move, "doc": [list(line) for line in doc]}


K = ["khai"]
EP1 = [
    s("Viên gạch nghìn năm", "Extreme close shot", "Two old red-brown bricks stacked on the mossy base of a tower at dusk, the thin dark seam between them in sharp focus, no people", [], "thap",
      ["A thread of mist drifts slowly across the seam between the bricks", "A single drop of water slides down the face of the upper brick and stops at the seam"], "day-vao", "am-phu",
      [("ke", "[curious] Có những ngọn tháp gạch ở miền Trung đứng hơn một nghìn năm. [whispers] Câu hỏi là: gạch dính nhau bằng gì?")]),
    s("Po Nagar", "Wide shot", "The Po Nagar brick tower complex on its hill at dusk with the main tower rising in the centre and three smaller towers beside it, mist at the base, no people", [], "thap",
      ["Smoke from a distant fire drifts across the sky behind the main tower", "The last orange light climbs up the face of the main tower and fades"], "keo-ra", "hoi-tuong",
      [("ke", "[calm] Ở Nha Trang, tháp Po Nagar từng là tháp gỗ, bị quân Java cướp phá và đốt. [slowly] Người Chăm dựng lại bằng gạch, xong năm 784.")]),
    s("Bốn tháp, hai mươi hai cột", "Medium wide shot", "A row of stone-based octagonal columns of an old tower hall in front of the brick towers at dusk, grass between the columns, no people", [], "thap",
      ["Mist curls slowly around the base of the octagonal columns", "A gust of wind bends the grass between the columns toward the towers"], "sang-phai", "am-phu",
      [("ke", "[curious] Cụm tháp còn bốn ngọn, nhà đón khách còn hai mươi hai cột tám cạnh. [calm] Quanh đó người ta tìm thấy cả lò nung gạch.")]),
    s("Lò nung", "Medium shot", "The glowing mouth of a wood-fired brick kiln at night with stacks of unfired bricks beside it, sparks rising in the dark, no people", [], "lo",
      ["Fresh sparks burst from the mouth of the kiln and drift upward", "The fire inside flares brighter and lights up the stacked bricks"], "dung-yen", "am-ap",
      [("ke", "[calm] Gạch được nung trong lò đốt củi, một quan chức ở Mỹ Sơn kể lại. [serious] Còn cách xây, một bài báo gọi thẳng: mới chỉ là giả thuyết.")]),
    s("Nhóm chuyên gia Ý", "Medium shot", "A dim bench with two old red-brown bricks under a bright lamp and a magnifier, empty glass vials in a rack beside them, no people", [], "phong",
      ["The lamp light shifts slowly across the surface of the two bricks", "A small glass vial rolls a few centimetres and stops against the brick"], "day-vao", "dem",
      [("ke", "[curious] Báo Tiền Phong năm 2010 kể: một nhóm chuyên gia Ý làm việc ở nhóm tháp G tại Mỹ Sơn. [calm] Họ đem mẫu giữa hai viên gạch cổ về Milan.")]),
    s("Dầu rái", "Close shot", "A glass vial with a tiny amount of amber resin held against a bright lamp on the lab bench, a brick behind it, no people", [], "phong",
      ["The amber resin inside the vial turns slowly and catches the lamp light", "A drop of resin slides down the inside of the glass toward the bottom"], "day-vao", "am-ap",
      [("ke", "[surprised] Kết quả sơ bộ: trong mẫu có một hợp chất thường thấy ở dầu rái, nhựa của một loại cây rừng. [whispers] Tin này lan đi rất nhanh.")]),
    s("Chữ tương thích", "Medium close shot", "Khai sits at the desk with the green lamp, a thin newspaper cutting in his hand and one finger on a single underlined line, his brows slightly raised", K, "ban",
      ["He taps the underlined line once and looks up at the viewer", "He sets the cutting down and shakes his head slowly"], "dung-yen", "dem",
      [("ke", "[serious] Nhưng chính trưởng nhóm nói rõ: không dám khẳng định đó là chất người Chăm đã dùng để xây. [slowly] Chỉ dám nói: tương thích.")]),
    s("Ba câu hỏi", "Medium shot at the desk", "Khai at the desk laying three blank slips of paper in a row on the blotter under the lamp, three fingers raised", K, "ban",
      ["He puts down the first slip and the lamp light brightens on it", "He puts down the second slip and leaves the third one in his hand"], "day-vao", "dem",
      [("ke", "[thoughtful] Ba câu hỏi khác nhau: có dầu rái trong mẫu không, người Chăm có dùng để xây không, người trùng tu có dùng không. [firm] Mới trả lời được câu đầu.")]),
    s("Đoàn chuyên gia Ấn Độ", "Wide shot", "A hill of ancient brick towers at dawn with light wooden scaffolding on one side of a tower and a small tarpaulin tent beside it, no people", [], "thap",
      ["Dawn light slides across the scaffolding and the brick face behind it", "Morning mist lifts slowly from the base of the scaffolding"], "keo-ra", "hoi-tuong",
      [("ke", "[calm] Chuyên gia Ấn Độ phục hồi các nhóm tháp K, A, H từ năm 2017 đến 2021. [curious] Một người trong đoàn nói: nhựa được trộn với bột để làm chất kết dính.")]),
    s("Chỉ thay viên hỏng", "Medium close shot", "Two hands in the lamp light placing one pale new brick into a gap in a wall of old red-brown bricks, seen as a close-up of the wall only, no faces", [], "phong",
      ["The new brick slides into the gap and its edge sits level with the old ones", "A thin line of resin glistens in the seam around the new brick"], "dung-yen", "am-ap",
      [("ke", "[calm] Họ dựng lại theo đúng thiết kế cũ, chỉ thay viên gạch hỏng hoặc mất. [serious] Vậy nhựa cây có mặt trong trùng tu. Chưa ai chứng minh người xưa cũng làm thế.")]),
    s("Xi măng", "Medium shot", "Khai at the desk holding two newspaper cuttings apart in his hands, one in each, with a puzzled look, the lamp between them", K, "ban",
      ["He lifts the left cutting and then lowers it to weigh it against the right one", "He puts both cuttings on the desk side by side and rests his chin on his folded hands"], "dung-yen", "dem",
      [("ke", "[doubtful] Một người phụ trách bảo tồn nói không thể dùng xi măng ở Mỹ Sơn. [tense] Nhưng một bài khác ghi: đội Ba Lan từng gia cố tháp bằng xi măng, từ 1981 đến 1995.")]),
    s("Vài triệu năm", "Close shot", "A newspaper cutting on the desk with one sentence marked in red pencil, Khai's hand holding the pencil above it, the lamp light on the paper", K, "ban",
      ["The red pencil circles the marked sentence once", "Khai lifts his eyes from the paper toward the viewer"], "day-vao", "am-phu",
      [("ke", "[curious] Còn một dòng khiến tôi dừng lại: có bài ghi các nhà khoa học Ý tìm thấy chất kết dính từ vài triệu năm trước. [whispers] Con số ấy có thật không?")]),
]
EP2 = [
    s("Con số nhầm", "Medium shot at the desk", "Khai at the desk with a small ancient-looking brick and a calendar-like paper timeline of blank marks, one finger on the long left end", K, "ban",
      ["He slides his finger along the timeline from the left end toward the brick", "He taps the brick once and raises one eyebrow"], "day-vao", "dem",
      [("ke", "[amused] Một bài báo ghi chất kết dính có từ vài triệu năm trước. [firm] Tháp Chăm mới hơn một nghìn năm. Con số ấy chắc chắn nhầm.")]),
    s("Không sửa lại", "Close shot", "A newspaper cutting with one blurred sentence under a magnifier on the desk, the lamp light moving over the glass, no people", [], "ban",
      ["The magnifier slides slowly along the blurred sentence", "The lamp flickers once and the sentence is clear for a moment"], "dung-yen", "dem",
      [("ke", "[calm] Bài báo dẫn từ một trang bách khoa mở, và không sửa lại con số ấy.")]),
    s("Hai mốc không trùng", "Medium shot", "Khai at the desk comparing two blank calendar pages, one marked with a small circle and the other with a small triangle, a puzzled look", K, "ban",
      ["He holds up the page with the circle and glances at the other page", "He puts the pages down far apart from each other on the desk"], "dung-yen", "dem",
      [("ke", "[thoughtful] Nhóm Ý làm việc ở Mỹ Sơn từ khi nào? [doubtful] Một nguồn ghi từ năm 1997, nguồn khác gắn với dự án của UNESCO năm 2003. Hai mốc không trùng.")]),
    s("Điều khá chắc", "Wide shot", "The brick towers at night under a pale moon with warm light glowing inside one arched niche, mist around the base, no people", [], "thap",
      ["The warm light in the niche steadies and the mist settles", "The moon moves out from behind a thin cloud and brightens the brick faces"], "keo-ra", "hoi-tuong",
      [("ke", "[confident] Có ba điều khá chắc: gạch được nung trong lò, tháp được xây bằng gạch, và nhựa cây được dùng khi trùng tu gần đây.")]),
    s("Điều chưa chứng minh", "Medium shot", "The bench with two old bricks and an empty notebook under a lamp, an empty rack of vials beside it, no people", [], "phong",
      ["The lamp light dims slowly over the two bricks", "A page of the notebook turns by itself and lies open and blank"], "dung-yen", "am-phu",
      [("ke", "[serious] Còn ba điều chưa ai chứng minh: người xưa có dùng nhựa không, dùng loại nào, và nung xây ra sao. [slowly] Chính một bài báo gọi chúng là giả thuyết.")]),
    s("Cách đọc tiêu đề", "Medium close shot", "Khai at the desk looking directly at the viewer holding up one newspaper cutting with a large blurred headline in front of him", K, "ban",
      ["He lowers the cutting a little and tilts his head", "He draws a small cross over the headline with a pencil"], "dung-yen", "dem",
      [("ke", "[calm] Bạn tự kiểm được: nếu người nghiên cứu chỉ dám nói tương thích, thì tiêu đề nào ghi chắc chắn là chưa đúng với nguồn.")]),
    s("Nhìn kỹ mạch gạch", "Extreme close shot", "The thin dark seam between two old bricks in raking evening light, tiny grains and a few strands of moss in the seam, no people", [], "thap",
      ["Raking light moves slowly along the seam and the grains sparkle", "A tiny insect crosses the seam and disappears into the shadow"], "day-vao", "am-phu",
      [("ke", "[curious] Nếu tới Mỹ Sơn, hãy nhìn mạch giữa hai viên gạch. [whispers] Cả hai nguồn đều nhắc tới nó, và chưa ai nói hết.")]),
    s("Vì sao khó", "Wide shot", "A brick tower in dusk with several different patches visible on its wall, older darker bricks next to paler repaired sections, scaffolding poles at the side, no people", [], "thap",
      ["Mist moves across the wall from the darker patch to the paler repaired patch", "The dusk light turns the paler patches slightly warmer"], "sang-trai", "hoi-tuong",
      [("ke", "[thoughtful] Vì sao khó kết luận? Tháp đã được sửa nhiều lần, nên mẫu lấy ra có thể lẫn vật liệu của nhiều thời kỳ.")]),
    s("Ba lần can thiệp", "Medium wide shot", "A set of three different piles on a table under a lamp: grey cement powder, pale bricks, and a small dish of amber resin, no people", [], "phong",
      ["Dust from the cement powder slowly settles on the table", "The amber resin in the dish catches a slow reflection of the lamp"], "dung-yen", "dem",
      [("ke", "[calm] Ba Lan gia cố bằng xi măng trong những năm 1981 đến 1995. Ý và Ấn Độ sau đó làm việc với gạch và nhựa.")]),
    s("Điều đã biết", "Medium shot", "Khai at the desk with a small old brick standing upright in front of him, one hand resting on top of it, the green lamp glowing", K, "ban",
      ["He presses the brick lightly with his palm as if testing its weight", "He lifts his hand and the brick stays standing in the lamp light"], "day-vao", "am-phu",
      [("ke", "[confident] Điều đã biết: dầu rái có trong mẫu Ý phân tích và trong công cuộc trùng tu. [softly] Điều chưa biết: người xưa có dùng nó hay không.")]),
    s("Câu hỏi đổi nghĩa", "Medium close shot", "Khai at the desk in profile with the small old brick in front of him, a thin line of lamp light across his eyes, the desk otherwise empty", K, "ban",
      ["He turns his head toward the viewer slowly", "The lamp light narrows and leaves only his eyes and the brick lit"], "day-vao", "am-phu",
      [("ke", "[whispers] Vậy câu hỏi đã đổi. Không còn là gạch dính bằng gì, mà là chúng ta đang giữ tháp bằng thứ người xưa chưa chắc từng dùng.")]),
    s("Của người xưa không", "Wide shot", "A single brick tower standing alone against a deep blue dusk sky with the last light on its top tier and a window of warm light in its lowest niche, no people", [], "thap",
      ["The warm light in the niche flickers once and holds", "The last light leaves the top tier and the tower turns dark blue"], "keo-ra", "am-phu",
      [("ke", "[curious] Nếu một ngọn tháp được giữ nguyên nhờ cách làm của người đi sau, thì đó còn là tháp của người xưa không? Bạn nghĩ sao?")]),
]
POSTS = [
    {"arc": "Bài 1: Gạch dính bằng gì", "youtube": {"title": "Gạch tháp Chăm dính nhau bằng gì? Hồ sơ dầu rái | Phần 1",
     "text": "Có những ngọn tháp gạch đứng hơn một nghìn năm mà không ai biết chắc gạch dính nhau bằng gì. Một nhóm chuyên gia Ý tìm thấy hợp chất thường có trong dầu rái, nhưng chính họ chỉ dám nói tương thích.\\n\\nBạn nghĩ người Chăm đã làm gì?"}, "scenes": EP1},
    {"arc": "Bài 2: Điều chưa chứng minh", "youtube": {"title": "Con số vài triệu năm và điều chưa chứng minh ở tháp Chăm | Phần cuối",
     "text": "Một bài báo ghi chất kết dính có từ vài triệu năm trước. Tôi kiểm nguồn, đặt điều đã biết cạnh điều chưa biết, và câu hỏi đổi nghĩa.\\n\\nNếu tháp được giữ bằng cách của người đi sau, nó còn là tháp của người xưa không?"}, "scenes": EP2}]
data = {"series": "gach-thap-cham", "name": "Hồ Sơ Gạch Tháp Chăm", "niche": "Giải mã bí ẩn có thật", "chuyen_dong": "phim",
        "title": "Gạch tháp Chăm dính nhau bằng gì?", "title_highlight": "dính nhau bằng gì",
        "summary": "Hồ sơ về chất kết dính giữa các viên gạch tháp Chăm: nhóm chuyên gia Ý tìm thấy hợp chất thường có trong dầu rái, nhưng chưa ai chứng minh người xưa đã dùng nó để xây.",
        "rules": ["Mỗi chi tiết nói rõ nguồn nào ghi.", "Hai nguồn trái nhau thì nói cả hai.", "Không nêu tên người thật, không dựng lời thoại cho người thật.",
                  "Điều chưa chứng minh thì nói là chưa chứng minh.", "Con số rõ ràng sai thì nói là sai và nói vì sao."],
        "sources": [{"name": "Tiền Phong 2010", "url": "https://tienphong.vn/Van-Hoa/521917/Viet-lai-chuyen-ngan-nam-tpp.html"},
                    {"name": "VietNamNet 2019", "url": "https://vietnamnet.vn/en/mysteries-of-my-son-sanctuary-unveiled-through-restoration-550730.html"},
                    {"name": "Pháp Luật TP.HCM 2017", "url": "https://plo.vn/bi-an-thap-cham-po-inu-nagar-post437723.html"}],
        "cover": {"characters": ["khai"], "location": "ban", "mood": "am-phu",
                  "action": "Khai sits at the desk lit by the green lamp holding a small old red-brown brick up between two fingers and looking at the thin dark seam on its side, blurred newspaper cuttings around him"},
        "characters": [KHAI], "locations": [DESK, *PLACES], "giong": GIONG, "posts": POSTS}
Path("stories/gach-thap-cham.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
