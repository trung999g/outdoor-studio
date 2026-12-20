"""Thêm ngoặc kép cho lời thoại trong stories/bua-com-chieu.json và ghi giong.json (danh sách đoạn theo người nói).
Chạy ở thư mục gốc dự án: PYTHONPATH=. python phan-tich-ngach-moi/them-ngoac-bua-com.py"""
import json, re

P = "stories/bua-com-chieu.json"
s = json.load(open(P, encoding="utf-8"))

# (bài 0-3, cảnh 1-15): [(đoạn gốc cần bọc ngoặc, người nói)] theo thứ tự xuất hiện
Q = {
 (0, 2): [("chủ cũ để lại chiếc bàn gỗ, cô cứ dùng.", "hai")],
 (0, 3): [("con ở một mình hả, trưa trưa nhớ đóng cửa sổ bếp nghe con.", "sau")],
 (0, 11): [("máy rẻ tiền thôi, cuối tuần tớ qua xem cho.", "khanh")],
 (0, 14): [("bà Tư ở căn con, bả ăn trưa lúc mười hai giờ mười.", "sau")],
 (0, 15): [("con đừng ăn trước bả, đừng nói chuyện với bả, bả đói lâu lắm rồi.", "sau")],
 (1, 1): [("mười lăm năm trước bà Tư ở một mình căn 904, con trai đi Úc không về, bà mất chín ngày mới có người hay.", "hai")],
 (1, 2): [("người ta tìm thấy bà ngồi bên bàn, trước mặt còn bát cơm đã nguội. Người thuê nào về sau cũng dọn đi vì bát cơm ấy.", "hai")],
 (1, 6): [("nếu là ma thì cũng có đuôi mạng, để tớ xem nó nhòe kiểu gì.", "khanh")],
 (1, 7): [("con ăn cơm chưa?", "tu")],
 (1, 8): [("Tuấn ơi, con ăn cơm chưa?", "tu")],
 (1, 10): [("có vẻ mỗi lần cậu ăn ngay trong nhà, bà lại đói thêm. Cậu đang cho bà mượn cái đói của mình.", "khanh")],
 (1, 12): [("nó lấy đói của con rồi. Phải cho bả thấy có người ngồi ăn cùng thật sự.", "sau")],
 (1, 14): [("má nhớ con quá, Tuấn à.", "tu")],
 (2, 2): [("chào anh, em đang ở căn 904 của mẹ anh. Mẹ anh nhờ em nhắn: Tuấn ơi, con ăn cơm chưa?", "phuong")],
 (2, 3): [("mẹ tôi chưa mất, bà vẫn đang chờ tôi ở nhà, đúng không?", "tuan")],
 (2, 5): [("tôi sợ nói ra anh Tuấn sẽ bán nhà. Tôi cứ nhận tiền anh ấy gửi, cứ nói bà khỏe.", "hai")],
 (2, 6): [("mười lăm năm bà ngồi ăn một mình, chú biết, mà chú không nói với ai một lời.", "phuong")],
 (2, 7): [("xong việc ở bên kia thì về ăn với má một bữa.", "tu")],
 (2, 8): [("tôi hứa về, nhưng đời cứ cuốn đi. Tôi tưởng mình còn nhiều thời gian lắm.", "tuan")],
 (2, 9): [("anh đến kịp bữa trưa mười hai giờ mười ngày mai.", "phuong")],
 (3, 2): [("mẹ anh ngồi ở đầu bàn. Anh đừng sợ, cũng đừng bỏ chạy.", "phuong")],
 (3, 4): [("má ơi, con về rồi. Con xin lỗi má, con về ăn cơm với má nè.", "tuan")],
 (3, 6): [("má ăn đi, con gắp cho má.", "tuan")],
 (3, 9): [("cảm ơn con đã cho má ăn.", "tu")],
}

giong = []
for pi, p in enumerate(s["posts"]):
    segs = []
    for si, sc in enumerate(p["scenes"], 1):
        vo = sc["voiceover"].replace("“", "").replace("”", "")
        order = []
        for frag, who in Q.get((pi, si), []):
            assert frag in vo, (pi, si, frag)
            vo = vo.replace(frag, "“" + frag + "”", 1)
            order.append(who)
        sc["voiceover"] = vo
        parts = re.split(r"(“[^”]*”)", vo)
        qs = list(order)
        for x in parts:
            x = x.strip()
            if not x:
                continue
            who = qs.pop(0) if x.startswith("“") else "dan"
            if segs and segs[-1][0] == si and segs[-1][1] == who:
                segs[-1][2] += " " + x
            else:
                segs.append([si, who, x])
    giong.append(segs)

json.dump(s, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(giong, open("stories/bua-com-chieu/giong.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for i, sg in enumerate(giong):
    print(i + 1, "đoạn", len(sg), "ký tự", sum(len(x[2]) for x in sg))
