# Thiết kế khóa: "Máy số 13 không ai đặt" (slug: may-so-13, 17/12/2026)

Nguồn dữ liệu: `stories/may-so-13.json` (sinh bằng `phan-tich-ngach-moi/viet-may-13.py`). Mô tả tiếng Anh trong JSON là bản khóa để Codex vẽ; bảng dưới đây là bản đọc cho người. Truyện kể ngôi thứ nhất (Phát) xen log máy, tin nhắn, sổ ghi ca. Chưa khóa, chưa vẽ.

## Bảng giọng (Speaker trong `giong/dialogue-N.txt`)

| Speaker | Vai | Quê quán, tuổi | Giọng gợi ý |
|---|---|---|---|
| 1 | Người kể (dan), cũng là Phát nhìn lại, đọc cả log và sổ | Sài Gòn, hơn 24 tuổi | Nam trẻ trung niên, trầm vừa, mệt, chậm ở chỗ sợ |
| 2 | Phát (lời thoại tại chỗ) | Sài Gòn, 24 | Nam miền Nam trẻ, nhanh khi sợ |
| 3 | Chú Tư | Tiền Giang, 58 | Nam miền Tây, chậm, ngái ngủ, trầm |
| 4 | Bé Na | Sài Gòn, 16 | Nữ miền Nam trẻ, trong, nhanh |
| 5 | Anh Duy | Quảng Nam, 35 | Nam Quảng trầm, nói ngắn |
| 6 | khach_13 / Khôi | không rõ | Nam trẻ, phẳng, hơi nghẹt như qua loa; bóp tiếng (lowpass) và thêm vang nhẹ khi là tin nhắn |

## Nhân vật (mô tả khóa, tiếng Anh, giữ nguyên chữ trong JSON)

- **Phát (24, Sài Gòn)**: sinh viên làm ca đêm, ngôi kể. Mặt: narrow tired face, dark circles under sharp dark eyes, thin straight eyebrows, a small mole under the left eye, slightly chapped lips. Tóc: black medium-length hair falling over the forehead. Trang phục: olive green bomber jacket over a black t-shirt, dark jeans, white sneakers. Vật ký hiệu: cracked-screen smartphone in one hand and a blank night-shift lanyard card on the chest. Cách nói: gõ sai "rùi", hay ba chấm cuối câu.
- **Chú Tư (58, Tiền Giang)**: chủ tiệm, hay ngủ gục, giữ ba luật cũ. Mặt: round heavy face with soft jowls, droopy sleepy eyelids, thick grey eyebrows, deep lines at the corners of the mouth. Tóc: thin grey hair combed flat to one side. Trang phục: faded checked short-sleeve shirt over a white undershirt, loose grey trousers, rubber sandals. Vật: old ledger book with a red cloth cover under the arm, plastic pen on a string.
- **Bé Na (16, Sài Gòn)**: cháu ngoại chú Tư, nhà sau tiệm, khách quen, không bị hại. Mặt: small round face with soft cheeks, big curious bright eyes, small nose, a gentle gap between the front teeth. Tóc: black hair in two low pigtails with pink scrunchies. Trang phục: loose yellow hoodie over a white school blouse, grey pleated skirt, canvas shoes. Vật: plastic cup of milk tea held with both hands, small bunny charm on her phone.
- **Anh Duy (35, Quảng Nam)**: kỹ thuật viên, nói ít, giữ điện. Mặt: long thin face with deep-set calm eyes, straight thin eyebrows, a faint scar over the left eyebrow, lean jaw. Tóc: short black hair with a few white strands at the temples. Trang phục: dark grey work vest with many pockets over a black t-shirt, cargo trousers, black work boots. Vật: USB drive on a black cord around the neck, small flashlight in the vest pocket.
- **Khách số 13 / Khôi (24, không rõ quê)**: người trực thứ mười hai chưa từng ký, ngồi máy 13 chín năm; trên hình luôn trong ánh xanh màn hình. Mặt: gaunt pale young face, deep sunken red-rimmed eyes, thin straight eyebrows, dry cracked lips, faint blue monitor glow on the skin. Tóc: short flat unwashed black hair. Trang phục: faded dark-blue net-cafe staff polo too big for thin shoulders, old slim jeans. Vật: thin pale fingers on a keyboard, faded staff name tag with a blurred scrawl. Không máu, không hình dạng đáng sợ quá mức: chỉ nhợt nhạt, mệt, buồn.

Quy tắc dùng: không ghép Phát và Khôi giống nhau trong cùng khung (Phát có nốt ruồi dưới mắt trái, tóc dài che trán, áo bomber xanh olive; Khôi gầy, mắt đỏ, polo xanh navy). Mọi bảng tên, thẻ, sổ chỉ là nét mờ, không chữ đọc được.

## Bối cảnh

- **Tiệm net đầu hẻm Gò Vấp (`tiem`)**: tiệm 24 giờ nhỏ ở đầu hẻm, hai dãy máy cũ dưới đèn tuýp lạnh, quầy lộn xộn có cuốn sổ và nồi cơm điện, cửa sau thông sang nhà gia đình, bàn cuối dãy tối có màn hình hỏng (máy 13), quạt kêu, dây điện rối dưới sàn. Không có tên tiệm, không bảng hiệu đọc được; không dùng tiệm thật.
- **Cầu Sài Gòn lúc ba giờ sáng (`cau`)**: cầu thép Sài Gòn nhìn từ lối đi bộ, dãy đèn vàng dọc nhịp cầu, lan can sắt, sông tối có sương mỏng, đường dốc lên cầu, vài xe container xa; mười một chiếc điện thoại dựng thẳng dọc lan can, màn hình sáng xanh nhạt, không ai cầm. Một chi tiết thật: dốc lên cầu và dãy đèn vàng. Không có cảnh nhảy cầu, không người trên lan can.
- **Đường Nguyễn Huệ vắng (`pho`)**: phố đi bộ Nguyễn Huệ lúc ba giờ sáng, vỉa hè rộng trống, hai hàng cây, đèn trang trí vàng ấm, tầm nhìn thẳng ra phía sông, không người, một xe máy dựng bên lề. Chi tiết thật: phố đi bộ rộng và hàng cây.
- **Cao ốc cũ quận 5 và thang máy tầng 13 (`caoc`)**: cao ốc cũ nhiều tầng tắt đèn, sảnh kính phủ bụi không bảo vệ, một thang máy cũ có bảng số đồng, màn hình số nhảy từ mười hai lên mười bốn, có một nút giữa không nhãn; hành lang tối, sơn bong, vết ẩm. KHÔNG nêu tên tòa nhà, không biển hiệu, không dùng kiến trúc nhận ra được của Thuận Kiều Plaza. Chi tiết thật: kiểu thang máy cũ và bảng số.
- **Phòng net bỏ hoang tầng 13 (`phong`)**: phòng net bỏ hoang, mười ba bàn thẳng hàng, màn hình đen kiểu cũ phủ bụi, mạng nhện, trần nứt, ghế nhựa phủ bụi, chỉ màn hình thứ mười ba sáng xanh lạnh, quạt chạy, cửa kính mờ.

## Phối màu theo `mood`
`am-phu` cho mọi cảnh máy 13/cầu/tầng 13; `dem` cho đêm trực thường; `am-ap` chỉ cảnh sáng sớm, kết ván; `hoi-tuong` cho lời kể chuyện cũ (chú Tư, Khôi).

## Hook 5-6 giây (kiểu 6 + kiểu 2, khác Xe: không đếm số, không câu "Dạ, có")
Chữ lên hình (mỗi dòng tối đa 40 ký tự):
1. `3 GIỜ 13 PHÚT.`
2. `MÁY SỐ 13 TỰ BẬT`
3. `TIN NHẮN GÕ DỞ GỬI CHO TÔI`
4. `TÔI CHƯA KỂ TÊN CHO AI.`
Lời mở: "Màn hình máy số mười ba tự bật. Trên đó đang gõ dở một tin nhắn gửi cho tôi. Mà tôi chưa kể tên mình cho ai trong tiệm này."
Hình: màn hình đen, gõ từng ký tự "Phát ơi, ra cầu đi, mình đang đợi rùi..." (có lỗi "rùi"), con trỏ nhấp nháy; đồng hồ góc dưới nhảy từ 03:12 sang 03:13 đúng nhịp. Âm: tiếng bàn phím gõ khô, thông báo "ting" ngắt nhịp, nhịp lặng trước cú nổ, đuôi ngân tắt dần qua bìa chương 1 (theo `hook5.py`).
Dữ liệu hook ghi ở `stories/may-so-13/giong/hook-may13.txt`.

## Lưu ý khóa
Cần thêm hồ sơ quê quán đã có (đủ). Chưa khóa khi chưa chạy Codex vẽ thiết kế; mọi thay đổi sau khóa phải xóa dòng trong `khoa.json`.
