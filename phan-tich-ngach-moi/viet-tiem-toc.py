"""Viết stories/tiem-toc.json (kinh dị nghề nghiệp ca đêm, hook kiểu 8: kết quả trước nguyên nhân). Chạy từ thư mục dự án."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from studio import voice  # noqa: E402

TU = {"id": "tu", "name": "Tú", "age": 22, "role": "Thợ học việc ở tiệm tóc, người kể chuyện", "que_quan": "Tiền Giang, miền Nam",
      "face": "a young round face, soft dark brown eyes, thick straight eyebrows, a small scar on the chin, a small nose",
      "hair": "short black hair with a messy fringe over the forehead",
      "outfit": "a plain grey t-shirt under a black barber apron, dark jeans, rubber slippers",
      "signature_prop": "a silver comb in the chest pocket of the apron",
      "voice": "Nam Nam Bộ, 20-25 tuổi, giọng trẻ, hay lo"}
BAY = {"id": "bay", "name": "Chú Bảy", "age": 62, "role": "Chủ tiệm tóc", "que_quan": "Cà Mau, miền Nam",
       "face": "a thin tired face, deep wrinkles, heavy drooping eyelids, thick grey eyebrows, a long straight nose",
       "hair": "short silver-white hair combed flat to one side",
       "outfit": "a faded white short-sleeve shirt under a black barber apron, grey trousers",
       "signature_prop": "a pair of old scissors tied with red thread hanging from his neck on a string",
       "voice": "Nam Nam Bộ, 60-65 tuổi, trầm, chậm, buồn"}
THANH = {"id": "thanh", "name": "Anh Thành", "age": 26, "role": "Học trò cũ của chú Bảy, khách đêm", "que_quan": "Long An, miền Nam",
         "face": "the face is never shown: always turned away, or hidden in deep shadow under the brim of a flat cap",
         "hair": "long wet black hair falling past the shoulders, dripping",
         "outfit": "a long wet grey raincoat and a dark flat cap, water dripping from the cuffs",
         "signature_prop": "a silver barber comb held in the right hand",
         "voice": "Nam Nam Bộ, 25-30 tuổi, thì thào, lạnh"}
GIONG = {"ke": {"giong": voice.NARRATOR, "tuoi": 25, "vai": "Tú, người kể"},
         "bay": {"giong": "Hai Ly - Deep, Serious and Resonant", "tuoi": 62, "vai": "chú Bảy, trầm, chậm, buồn"},
         "tu": {"giong": "Đuc Huy", "tuoi": 22, "vai": "Tú, trẻ, hay lo"},
         "thanh": {"giong": "Minh Tri - Authentic Southern Vietnamese", "tuoi": 26, "vai": "anh Thành, thì thào, lạnh"}}
PLACES = [
    {"id": "tiem", "name": "Tiệm tóc", "look": "a narrow old barbershop at night with three leather barber chairs in a row facing a long wall mirror, black and white checkered tile floor, the third chair on the right with an old pair of scissors tied with red thread hanging from the corner of its mirror, a glass front door on the left with a small bell above it, one weak fluorescent tube, no writing anywhere"},
    {"id": "hem", "name": "Hẻm đêm mưa", "look": "a narrow rainy alley at night in Saigon, wet concrete, tangled power lines overhead, the barbershop at the far end with a dim yellow glass door and a blank unlit sign above it, puddles reflecting the light, no writing anywhere"},
    {"id": "gac", "name": "Gác trọ", "look": "a tiny attic room above a barbershop, a single mattress on the wooden floor, one small window streaked with rain, a bare hanging bulb, a plastic clothes rack, no writing anywhere"}]


def s(title, camera, action, people, place, motion, move, mood, doc):
    return {"title": title, "voiceover": " ".join(voice.spoken(text) for _, text in doc), "camera": camera, "action": action,
            "characters": people, "location": place, "mood": mood, "motion": motion, "may_quay": move, "doc": [list(line) for line in doc]}


EP1 = [
    s("Sáng hôm sau", "Wide shot from the doorway", "Tu stands in the shop doorway at pale dawn seen from the side, the floor around the third barber chair buried under a heap of long black hair, a pair of scissors lying in the middle of it", ["tu"], "tiem",
      ["He takes one slow step back and the heap of hair settles lower", "He raises a hand to his mouth while one long strand slides across the tiles toward his slipper"], "day-vao", "am-phu",
      [("ke", "[tense] Sáng nay, ghế số ba ngập trong tóc dài đen. [whispers] Mà cả tiệm chỉ có mình tôi.")]),
    s("Một tháng trước", "Wide shot", "Tu walks into the rainy alley at dusk with a cloth bag on his shoulder toward the dim yellow door of the barbershop at the far end", ["tu"], "hem",
      ["He walks three steps forward and shifts the bag higher on his shoulder", "He stops before the glass door and lifts his hand toward the little bell"], "sang-phai", "hoi-tuong",
      [("ke", "[calm] Hồi tháng trước, tôi xin học nghề ở tiệm tóc cuối hẻm. [warmly] Chú Bảy cho tôi ở luôn trên gác.")]),
    s("Hai điều", "Medium shot", "Chu Bay stands beside the third empty barber chair with one hand resting on its back, speaking seriously to Tu who stands in front of him with his head lowered", ["tu", "bay"], "tiem",
      ["Chu Bay lifts two fingers and looks straight at Tu", "Tu nods slowly while Chu Bay's hand taps the empty chair twice"], "dung-yen", "am-phu",
      [("ke", "[serious] Đêm đầu, chú Bảy dặn:"), ("bay", "[solemn] Một, qua mười một giờ, ghế số ba để trống. Ai vào cũng nói hết chỗ. [stern] Hai, cắt tóc cho ai cũng phải nhìn mặt họ trong gương.")]),
    s("Tôi nghĩ sai", "Medium close shot", "Tu sits cross-legged on the mattress in the attic room scratching his head and smiling to himself, a bare bulb above him", ["tu"], "gac",
      ["He scratches his head with one hand and shrugs", "He lies back on the mattress with his hands behind his head and a small grin"], "dung-yen", "am-ap",
      [("ke", "[amused] Tôi nghĩ ông sợ khách say quỵt tiền. [casual] Nên tôi gật đầu cho xong chuyện.")]),
    s("Chiếc kéo chỉ đỏ", "Close shot", "An old pair of scissors tied with red thread hangs from the corner of the mirror of the third barber chair, the chair empty below it, the reflection of the shop dark in the glass", [], "tiem",
      ["The red thread swings a little to the left although the air is still", "The scissors turn slowly on the thread until their blades point at the empty chair"], "day-vao", "am-phu",
      [("ke", "[curious] Ở gương ghế số ba treo một chiếc kéo cũ, buộc chỉ đỏ. [whispers] Chú dặn không ai được đụng vào.")]),
    s("Cắt như cắt cỏ", "Medium shot", "Chu Bay stands behind Tu pointing at a mannequin head on the first chair that has a crooked ugly haircut, Tu holding the scissors with an embarrassed face", ["tu", "bay"], "tiem",
      ["Chu Bay flicks Tu's ear with two fingers and shakes his head", "Tu rubs his ear with a sheepish grin while Chu Bay turns the mannequin head to show the crooked cut"], "sang-trai", "am-ap",
      [("bay", "[irritated] Cắt gì như cắt cỏ vậy con! Tai người ta chứ đâu phải tai heo!"), ("ke", "[amused] Tuần đầu, tôi cắt đứt tai ba cái đầu giả.")]),
    s("Mười một giờ năm phút", "Medium shot", "Tu sweeps the floor alone in the shop at night while behind him the glass door opens and a tall man in a wet grey raincoat and flat cap stands in the doorway with rain behind him, his face hidden in shadow", ["tu", "thanh"], "tiem",
      ["Tu stops sweeping and slowly turns his head toward the door", "The man in the raincoat takes one step in and water drips from his cuffs onto the tiles"], "day-vao", "am-phu",
      [("ke", "[tense] Đêm thứ tám, chú Bảy lên gác ngủ. [whispers] Mười một giờ năm phút, chuông cửa kêu.")]),
    s("Hết chỗ", "Medium close shot", "Tu stands with the broom held in front of him like a shield facing the man in the wet raincoat who stands close, face hidden under the flat cap, one hand holding a silver comb", ["tu", "thanh"], "tiem",
      ["Tu backs away one step and shakes his head", "The man tilts his flat cap toward the third chair and holds out the comb"], "dung-yen", "am-phu",
      [("tu", "[nervous] Dạ hết chỗ rồi anh."), ("thanh", "[whispers] Anh chỉ tỉa phía sau thôi. Ghế kia trống mà."), ("ke", "[tense] Giọng anh ấy lạnh như nước mưa.")]),
    s("Đứng dưới mưa", "Wide shot", "The man in the wet grey raincoat and flat cap stands motionless in the middle of the rainy alley seen from behind, facing the barbershop at the far end with its yellow door", ["thanh"], "hem",
      ["Rain falls harder and he does not move", "His long wet hair lifts slightly in the wind as the yellow light of the door flickers"], "keo-ra", "am-phu",
      [("ke", "[calm] Tôi nói hết chỗ. Anh ấy quay ra, đứng dưới mưa tới sáng. [tired] Bảy đêm liền như vậy.")]),
    s("Im lặng", "Medium shot", "Tu in the dark barbershop with the fluorescent tube off, only the glow from the street on the glass door, standing very still beside the first chair with his hand on the switch", ["tu"], "tiem",
      ["He holds his breath and his hand drops from the switch", "The little bell above the locked door swings once by itself"], "dung-yen", "dem",
      [("ke", "[whispers] Tôi tắt đèn. Cả tiệm im phăng phắc. [pause] Rồi chuông cửa kêu một tiếng, dù cửa đã khóa.")]),
    s("Chú Bảy về quê", "Medium shot", "Chu Bay with a small bag in his hand stands at the glass door in the evening speaking to Tu who stands in front of him with his hands clasped", ["tu", "bay"], "tiem",
      ["Chu Bay puts a hand on Tu's shoulder and looks at the third chair", "Chu Bay opens the door and steps out while Tu watches with a worried face"], "keo-ra", "hoi-tuong",
      [("bay", "[sad] Chú về quê dự đám giỗ một đêm. Coi tiệm cho kỹ, nghen con."), ("tu", "[nervous] Dạ, con nhớ hai điều rồi.")]),
    s("Ghế tự xoay", "Wide shot", "The barbershop at night with the three leather chairs in a row and Tu standing frozen near the doorway, the third chair slowly turning by itself to face the glass door", ["tu"], "tiem",
      ["The third chair turns a quarter turn toward the door with a creak", "The chair completes its turn and the red thread scissors on its mirror swing violently"], "dung-yen", "am-phu",
      [("ke", "[whispers] Mười một giờ năm phút, chuông cửa kêu. [ominous] Ghế số ba tự xoay về phía cửa.")]),
]
EP2 = [
    s("Quên điều thứ hai", "Medium shot from behind", "Tu stands behind the third chair where the man in the wet grey raincoat and flat cap sits seen only from behind, water dripping from his sleeves onto the footrest", ["tu", "thanh"], "tiem",
      ["Tu lifts the barber cape and drapes it over the man's shoulders", "The man lowers his head and a puddle spreads under the chair"], "day-vao", "am-phu",
      [("ke", "[tense] Anh ấy bước vào, tôi quên cả hết chỗ. [whispers] Tôi chỉ thấy cổ áo mưa nhỏ nước xuống sàn.")]),
    s("Tóc dài ra", "Close shot", "Tu's hands cutting the long wet black hair at the nape of the seated man seen from behind, long strands falling in heaps on the floor around the chair", ["tu", "thanh"], "tiem",
      ["Tu cuts a long lock and a new lock grows right behind the blades", "The pile of hair on the floor rises up to the footrest of the chair"], "dung-yen", "am-phu",
      [("ke", "[whispers] Tôi cắt phía sau. Cắt hoài mà tóc cứ dài ra, rơi thành từng đống.")]),
    s("Ngắn nữa đi", "Medium shot from behind", "Tu with trembling hands holding the scissors behind the seated man in the raincoat whose head is slightly turned toward the mirror, face hidden by the cap brim", ["tu", "thanh"], "tiem",
      ["The man's head turns a little more toward the mirror and Tu flinches", "Tu cuts again with shaking fingers and sweat runs down his temple"], "dung-yen", "dem",
      [("thanh", "[low voice] Ngắn nữa đi em... ngắn nữa..."), ("tu", "[nervous] Dạ... dạ sắp xong rồi anh.")]),
    s("Mồ hôi lạnh", "Close shot", "Tu's face in profile with wide eyes fixed on the comb in his own hand, the edge of the big mirror just visible at the right side of the frame", ["tu"], "tiem",
      ["His eyes slide toward the mirror at the edge of the frame and stop", "He grips the comb tighter and his chin trembles"], "day-vao", "am-phu",
      [("ke", "[tense] Tay tôi run. Tôi nhớ điều thứ hai, mà không dám ngẩng lên nhìn gương.")]),
    s("Nhìn gương", "Wide shot", "The long wall mirror showing the barbershop with the third chair completely empty while Tu stands behind it holding scissors that cut the empty air, heaps of long hair on the floor", ["tu"], "tiem",
      ["The reflection of the scissors keeps cutting the air above the empty chair", "Tu's reflection looks up with wide eyes and drops the comb"], "dung-yen", "am-phu",
      [("ke", "[tense] Tôi ngẩng lên. [pause] [whispers] Trong gương, ghế số ba trống không. Chỉ có cây kéo của tôi đang cắt giữa không khí.")]),
    s("Chỉ đỏ đứt", "Close shot", "The old scissors with red thread fall from the corner of the mirror of the third chair, the red thread snapped, the scissors landing blade-down in the heap of hair", [], "tiem",
      ["The red thread snaps and the scissors drop", "The scissors stand upright in the hair for a moment and then slowly fall over"], "xuong", "am-phu",
      [("ke", "[ominous] Chiếc kéo chỉ đỏ rơi xuống, đứt chỉ. [whispers] Anh ấy nói:"), ("thanh", "[softly] Thầy chưa cắt xong cho anh.")]),
    s("Chú Bảy trở về", "Medium shot", "Chu Bay stands drenched in the open glass doorway at three in the morning with rain behind him and his face pale, Tu standing frozen in the shop facing him", ["tu", "bay"], "tiem",
      ["Chu Bay steps in and rain streams from his shirt onto the tiles", "He looks at the heaps of hair and slowly lowers his head"], "keo-ra", "hoi-tuong",
      [("ke", "[calm] Cửa mở. Chú Bảy đứng đó, ướt sũng, mặt trắng bệch."), ("bay", "[sad] Chú không về quê. Chú đứng ngoài hẻm từ chiều.")]),
    s("Anh Thành", "Medium close shot", "Chu Bay sits on the first barber chair with his hands on his knees and looks at the empty third chair in the dim light of the shop, the scissors on the floor beside him", ["bay"], "tiem",
      ["He picks up the fallen scissors and holds them in both hands", "He turns the scissors slowly so the broken red thread hangs from the handle"], "day-vao", "hoi-tuong",
      [("bay", "[sorrowful] Thành là học trò chú. Hai mươi năm trước, nó chết trong đêm bão, khi chú mới cắt cho nó nửa cái đầu.")]),
    s("Điều thứ ba", "Medium shot", "Chu Bay and Tu face each other between the second and third chairs in the dim shop, Chu Bay with his shoulders low and Tu with his mouth open in shock", ["tu", "bay"], "tiem",
      ["Tu takes one step back and puts a hand on the second chair", "Chu Bay lifts his head and looks at him without moving"], "dung-yen", "am-phu",
      [("bay", "[sorrowful] Chú không dám cắt xong. Vì ai cắt xong cho nó sẽ phải giữ ghế số ba thay nó."), ("tu", "[shocked] Vậy sao chú không nói con biết?")]),
    s("Nhát cuối", "Medium shot from behind", "Tu stands behind the third chair where the man in the wet raincoat sits, making the last cut with a steady hand, the man slowly rising from the chair as his figure turns to mist in the dim light", ["tu", "thanh"], "tiem",
      ["Tu makes one last cut and lowers the scissors", "The man stands, bows his head to Tu and dissolves into rain mist from the shoulders downward"], "keo-ra", "hoi-tuong",
      [("ke", "[calm] Tôi cắt nốt nhát cuối. Anh Thành đứng dậy, cúi đầu cảm ơn, rồi tan vào tiếng mưa.")]),
    s("Sáng hôm sau", "Medium close shot", "Tu in front of the long wall mirror at pale dawn touching the side of his own head where one streak of hair above the ear has turned white, the floor around the third chair clean and empty", ["tu"], "tiem",
      ["He lifts his hand to the white streak above his ear and stares at it", "He lowers his hand and glances at the third chair behind him in the mirror, which is slightly warm with a faint haze"], "day-vao", "am-phu",
      [("ke", "[sad] Sáng ra, đống tóc đã biến mất. Tóc mai của tôi bạc trắng một bên.")]),
    s("Điều chú không nói", "Medium shot", "Chu Bay stands in the doorway of the shop at dawn with his back to the street and his hand lifted to hold the red thread scissors, looking calmly at Tu with a faint relieved smile, the third chair behind him", ["bay"], "tiem",
      ["He lets the old scissors hang from his fingers and the light behind him brightens", "He turns and walks out into the dawn alley without looking back"], "keo-ra", "am-phu",
      [("bay", "[softly] Hai điều chú dặn là để con tò mò. [ominous] Chú chờ hai mươi năm mới có người dám cắt thay chú.")]),
]
POSTS = [
    {"arc": "Bài 1: Hai điều chú Bảy dặn", "youtube": {"title": "Ghế số ba trong tiệm tóc luôn để trống sau 11 giờ đêm | Phần 1",
     "text": "Sáng nay ghế số ba ngập trong tóc dài đen, mà cả tiệm chỉ có mình tôi. Chú Bảy dặn hai điều, tôi nghe rồi quên đúng đêm chú vắng nhà.\\n\\nNếu là bạn, bạn có cho người lạ ngồi vào ghế đó không?"}, "scenes": EP1},
    {"arc": "Bài 2: Ghế số ba", "youtube": {"title": "Vì sao chú Bảy cấm ngồi ghế số ba? Điều thứ ba chú không nói | Phần cuối",
     "text": "Tôi ngẩng lên nhìn gương, và ghế số ba trống không. Hai mươi năm trước ở tiệm này đã có một cái đầu cắt chưa xong.\\n\\nBạn nghĩ chú Bảy thương tôi hay lợi dụng tôi?"}, "scenes": EP2}]
data = {"series": "tiem-toc", "name": "Ghế Số Ba", "niche": "Kinh dị nghề nghiệp ca đêm", "chuyen_dong": "phim",
        "title": "Ghế số ba trong tiệm tóc luôn để trống sau mười một giờ", "title_highlight": "Ghế số ba",
        "summary": "Chú Bảy dặn hai điều: sau mười một giờ ghế số ba phải để trống, và cắt tóc cho ai cũng phải nhìn mặt họ trong gương. Tú phá cả hai trong đúng một đêm.",
        "rules": ["Sau mười một giờ, ghế số ba phải để trống: ai vào cũng nói hết chỗ.", "Cắt tóc cho ai cũng phải nhìn mặt họ trong gương.",
                  "Ai cắt xong cái đầu còn dở của anh Thành sẽ phải giữ ghế số ba thay anh."],
        "cover": {"characters": ["tu"], "location": "tiem", "mood": "am-phu",
                  "action": "Tu stands close in the foreground facing the viewer with a pale worried face and the silver comb in his hand, behind him in the long mirror the third barber chair is turned away from the viewer and buried under a heap of long black hair"},
        "characters": [TU, BAY, THANH], "locations": PLACES, "giong": GIONG, "posts": POSTS}
Path("stories/tiem-toc.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
