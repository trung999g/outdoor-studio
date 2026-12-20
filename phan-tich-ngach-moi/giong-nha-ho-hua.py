"""Ghi vai, cảm xúc và giọng vào stories/nha-ho-hua.json. Chạy sau viet-nha-ho-hua.py. Không đụng tới phần ảnh."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from studio import voice  # noqa: E402
from studio.common import STORIES, read_json, write_json  # noqa: E402

# Chỉ nhân vật trong giai thoại có giọng riêng. Lời con cháu và báo chí (người thật) do người kể thuật lại.
GIONG = {"ke": {"giong": voice.NARRATOR, "tuoi": 34, "vai": "Khải, người kể"},
         "quan-gia": {"giong": "Hai Ly - Deep, Serious and Resonant", "tuoi": 55, "vai": "quản gia, nghiêm và lạnh"},
         "ba-ke": {"giong": "Andea Vu - Mature, Warm, & Profound", "tuoi": 65, "vai": "bà cụ kể chuyện ở Chợ Lớn, chậm và bí hiểm"},
         "nguoi-hau": {"giong": "Nari - Bright, Lively and Youthful", "tuoi": 22, "vai": "người hầu gái, nhút nhát rồi hoảng loạn"}}
DOC = [[
    [("ke", "[mysterious] Người ta đồn ông nhốt con gái trên gác tòa nhà này. [pause] [whispers] Nhưng khi nó được xây, ông đã mất hơn hai mươi năm.")],
    [("ke", "[curious] Đó là giai thoại con ma nhà họ Hứa. Tòa nhà ấy nay là Bảo tàng Mỹ thuật Thành phố Hồ Chí Minh.")],
    [("ke", "[warmly] Người ta gọi ông là Chú Hỏa, thương nhân gốc Hoa giàu nổi tiếng. [softly] Lời đồn nói ông có một cô con gái, quý như báu vật.")],
    [("ke", "[sad] Rồi một ngày, cô không xuống nhà nữa. Gia đình chỉ nói:"), ("quan-gia", "[solemn] Cô bệnh mất rồi. Xin làm tang lễ lặng lẽ.")],
    [("ba-ke", "[whispers] Nhưng người ta nói cô vẫn còn sống đó con. [fearful] Cô mắc bệnh nan y, bị giữ trong căn phòng khóa kín trên gác.")],
    [("ke", "[tense] Chuyện kể, cơm được đẩy qua một khe nhỏ ở cửa."), ("quan-gia", "[stern] Đẩy vào rồi đi ngay. [cold] Không được nhìn mặt cô!")],
    [("ke", "[whispers] Đêm xuống, người ta đồn nghe tiếng khóc, [trembling] rồi thấy một bóng trắng đứng bên cửa sổ tầng trên.")],
    [("ba-ke", "[slowly] Khi cô mất thật, người ta kể quan tài bằng đá. [sorrowful] Ngày giỗ đầu, người nhà để lại váy trắng, búp bê và một tô gà.")],
    [("ke", "[tense] Lát sau người hầu quay lại. [whispers] Cô ngồi đó, ôm búp bê, tô gà đã vơi."), ("nguoi-hau", "[gasps] [screaming] Trời ơi, cô về rồi!")],
    [("ke", "[exhales] Đáng sợ thật. [skeptical] Nhưng một trang kể chuyện này tự ghi ở cuối: tin lấy từ diễn đàn, ngày tháng và tên có thể sai.")],
    [("ke", "[serious] Vậy thử kiểm hai con số. Nhiều nguồn ghi giống nhau: [slowly] Chú Hỏa mất năm một nghìn chín trăm lẻ một.")],
    [("ke", "[curious] Còn tòa nhà? Mốc sớm nhất chúng tôi tìm thấy là năm một nghìn chín trăm hai mươi bốn. [whispers] Vậy ai đã ở trên gác?")],
], [
    [("ke", "[whispers] Hai mươi ba năm. [serious] Người đã mất thì không thể khóa cửa một căn nhà chưa xây.")],
    [("ke", "[thoughtful] Các nguồn ghi năm xây không giống nhau, từ một chín hai bốn tới một chín ba bốn. [firm] Nhưng mốc nào cũng sau khi ông mất.")],
    [("ke", "[surprised] Lạ hơn nữa, con cháu nói ông không hề mang họ Hứa. [slowly] Ông họ Huỳnh, tên Huỳnh Văn Hoa.")],
    [("ke", "[calm] Tháng bảy năm 2006, con cháu từ Pháp về thăm. Một người khẳng định: [firm] Chú Hỏa không có người con gái nào.")],
    [("ke", "[doubtful] Nhưng loạt bài của báo Tuổi Trẻ năm 2025 lại nhắc tới các chị em gái trong nhà. [tense] Hai nguồn trái nhau.")],
    [("ke", "[low voice] Có con gái, chưa chắc đã có cô gái trên gác. [sad] Trong các nguồn đã đọc, không nơi nào đưa ra được mộ, ảnh hay giấy tờ của cô.")],
    [("ke", "[curious] Vậy chuyện từ đâu ra? Có tư liệu nói giai thoại oan hồn này đã lưu truyền từ lâu ở Chợ Lớn.")],
    [("ke", "[excited] Năm 1963, chuyện thành vở kịch. Năm 1973, thành phim, và được kể lại là gây cơn sốt vé ở Sài Gòn.")],
    [("ke", "[amused] Mỗi lần kể, chuyện lại thêm một chi tiết:"), ("ba-ke", "[whispers] khe cửa, quan tài, búp bê, [ominous] rồi chín mươi chín cánh cửa.")],
    [("ke", "[whispers] Còn tiếng khóc trên gác? [calm] Trong các bài đã đọc, không nhân viên bảo tàng nào kể là từng gặp.")],
    [("ke", "[confident] Điều đã biết: tòa nhà có thật, ông chủ có thật. [softly] Còn cô gái trên gác thì chưa ai chứng minh được.")],
    [("ke", "[sorrowful] Một cô gái có lẽ chưa từng tồn tại, mà cả thành phố vẫn nhớ. [whispers] Nếu tới đó, bạn dám lên tầng trên cùng không?")],
]]
path = STORIES / "nha-ho-hua.json"
made = read_json(path)
made["giong"] = GIONG
for post, scenes in zip(made["posts"], DOC, strict=True):
    for scene, lines in zip(post["scenes"], scenes, strict=True):
        scene["doc"] = [list(line) for line in lines]
        scene["voiceover"] = " ".join(voice.spoken(text) for _, text in lines)
write_json(path, made)
