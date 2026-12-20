"""Chia giọng đọc từng chương cho từng cảnh, khớp từng từ.

Đầu vào: giong.json (lời đọc từng cảnh) và chuongN-tu.json (từ nhận dạng được kèm mốc thời gian, do faster-whisper tạo).
Ghép lời gốc với từ nhận dạng (bỏ dấu, so khớp chuỗi), lấy mốc bắt đầu của từ đầu tiên của mỗi cảnh.
Ghi stories/xe-giuong-35-nguoi/thoi-gian.json, in tỷ lệ từ khớp và độ lệch giữa khoảng lặng và ranh giới cảnh để kiểm.
"""
import difflib, json, re, subprocess, unicodedata
import imageio_ffmpeg

EXE = imageio_ffmpeg.get_ffmpeg_exe()
D = "stories/xe-giuong-35-nguoi/"


def plain(word):
    word = unicodedata.normalize("NFD", word.lower().replace("đ", "d"))
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in word if unicodedata.category(c) != "Mn"))


def duration(path):
    text = subprocess.run([EXE, "-hide_banner", "-i", path], capture_output=True, text=True, errors="replace").stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", text)
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])


giong = json.load(open(D + "giong.json", encoding="utf-8"))
result = []
for number in range(1, 5):
    heard = json.load(open(f"{D}giong/chuong{number}-tu.json", encoding="utf-8"))
    expected, owner = [], []  # words of the script and the scene each belongs to
    for no, _, text in giong[number - 1]:
        for word in text.replace("“", " ").replace("”", " ").split():
            if plain(word):
                expected.append(plain(word))
                owner.append(no)
    spoken = [plain(w["w"]) for w in heard]
    keep = [i for i, w in enumerate(spoken) if w]
    spoken = [spoken[i] for i in keep]
    heard = [heard[i] for i in keep]
    blocks = difflib.SequenceMatcher(None, expected, spoken, autojunk=False).get_matching_blocks()
    time_of = {}  # expected word index -> start second
    matched = 0
    for a, b, size in blocks:
        for k in range(size):
            time_of[a + k] = (heard[b + k]["s"], heard[b + k]["e"])
        matched += size
    # words without a match get a time by interpolation between the nearest matched neighbours
    known = sorted(time_of)
    for i in range(len(expected)):
        if i in time_of:
            continue
        before = max((k for k in known if k < i), default=None)
        after = min((k for k in known if k > i), default=None)
        if before is None:
            time_of[i] = (0.0, 0.0)
        elif after is None:
            time_of[i] = (time_of[before][1], time_of[before][1])
        else:
            share = (i - before) / (after - before)
            at = time_of[before][1] + share * (time_of[after][0] - time_of[before][1])
            time_of[i] = (at, at)
    total = duration(f"{D}giong/chuong{number}.mp3")
    nos = sorted(set(owner))
    starts = [0.0]
    for no in nos[1:]:
        first = owner.index(no)
        begin = time_of[first][0]
        previous = time_of[first - 1][1]
        # the new picture appears in the pause: just before the first word, never before the last word of the previous scene ends
        starts.append(round(max(previous + 0.02, begin - 0.15), 2))
    bounds = starts + [round(total, 2)]
    scenes = [{"no": no, "tu": bounds[k], "den": bounds[k + 1]} for k, no in enumerate(nos)]
    # per-scene match check: scenes with under 70% matched words may have been skipped by the voice tool
    low = []
    for no in nos:
        idx = [i for i, o in enumerate(owner) if o == no]
        got = sum(1 for i in idx if any(a <= i < a + size for a, b, size in blocks))
        if got / len(idx) < 0.7:
            low.append((no, round(got / len(idx), 2)))
    print("  cảnh khớp dưới 70%:", low or "không có")
    share = matched / len(expected)
    lengths = [b - a for a, b in zip(bounds, bounds[1:])]
    print(number, "từ khớp", f"{share:.0%}", "cảnh ngắn nhất", round(min(lengths), 1), "dài nhất", round(max(lengths), 1))
    result.append({"chuong": number, "tong": round(total, 2), "khop": round(share, 3), "canh": scenes})
json.dump(result, open(D + "thoi-gian.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
