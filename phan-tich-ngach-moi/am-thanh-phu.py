"""Âm thanh phụ cho phim dài ben-tuong: bảng cue theo cảnh, tổng hợp bằng ffmpeg, trộn dưới giọng đọc.

Chạy: PYTHONPATH=. python phan-tich-ngach-moi/am-thanh-phu.py [chương ...]  (cwd = outdoor-studio)
Đọc stories/ben-tuong/giong/video-chuongN-nhac.mp4 (hình + giọng + nhạc), ghi video-chuongN-sfx.mp4 (hình giữ nguyên).
Mốc cảnh: giây (2.5 + tu của cảnh) vì giọng đi sau bìa 2.5 giây. Cue có thể gắn vào một từ cụ thể trong lời (neo theo nhận dạng).
Âm thanh phụ nhỏ hơn giọng ít nhất 12 dB (giọng trung bình khoảng -20 dB; cue được tính ở mức khoảng -33 dB).
"""
import json, re, subprocess, sys, unicodedata
import imageio_ffmpeg

EXE = imageio_ffmpeg.get_ffmpeg_exe()
D = "stories/ben-tuong/"
COVER = 2.5
S = 44100


def plain(word):
    word = unicodedata.normalize("NFD", word.lower().replace("đ", "d"))
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in word if unicodedata.category(c) != "Mn"))


def sources(kind, d=1.0, v=1.0):
    """ffmpeg filter chain that makes one sound, `d` seconds long (before the volume `v`)."""
    if kind == "gio":
        return (f"anoisesrc=d={d}:c=pink:a=0.6:r={S},bandpass=f=650:w=450,tremolo=f=0.4:d=0.7,"
                f"afade=t=in:d={d/3:.2f},afade=t=out:st={2*d/3:.2f}:d={d/3:.2f}")
    if kind == "banh_xe":  # vali kéo trên gạch
        return (f"anoisesrc=d={d}:c=brown:a=0.9:r={S},bandpass=f=480:w=320,tremolo=f=9:d=0.85,"
                f"afade=t=in:d=0.4,afade=t=out:st={d-0.5:.2f}:d=0.5")
    if kind == "buoc":  # một bước chân trên nền gạch
        return (f"aevalsrc='exp(-26*t)*sin(2*PI*({125*v}-70*t)*t)+0.5*exp(-170*t)*(random(0)-0.5)':d=0.3:s={S},lowpass=f=1100,"
                f"aecho=0.7:0.4:45|110:0.3|0.15")
    if kind == "keu_cua":  # cửa kẽo kẹt
        return (f"aevalsrc='0.5*sin(2*PI*(300+55*sin(2*PI*6*t)-70*t)*t)*sin(PI*t/{d})':d={d}:s={S},"
                f"bandpass=f=900:w=1200,aecho=0.6:0.4:60:0.25")
    if kind == "ding":  # chuông thang máy
        return (f"aevalsrc='exp(-4*t)*(sin(2*PI*1175*t)+0.45*sin(2*PI*1760*t))':d=1.3:s={S},aecho=0.7:0.5:90|200:0.3|0.15")
    if kind == "set":  # sấm xa
        return (f"anoisesrc=d={d}:c=brown:a=1.0:r={S},lowpass=f=170,afade=t=in:d=0.5,afade=t=out:st=0.7:d={d-0.7:.2f},"
                f"aecho=0.8:0.6:200|450:0.4|0.25")
    if kind == "vo_vo":  # đèn chập chờn, tiếng điện ù
        return (f"aevalsrc='0.5*sin(2*PI*100*t)+0.25*sin(2*PI*300*t)':d={d}:s={S},tremolo=f=17:d=0.95,"
                f"afade=t=in:d=0.1,afade=t=out:st={d-0.3:.2f}:d=0.3")
    if kind == "tim":  # nhịp tim
        return (f"aevalsrc='(exp(-34*mod(t,0.95))*sin(2*PI*58*t)+0.75*exp(-34*mod(t+0.72,0.95))*sin(2*PI*50*t))*min(1,t*2)':d={d}:s={S},"
                f"afade=t=out:st={d-0.6:.2f}:d=0.6")
    if kind == "rot":  # rót trà
        return (f"anoisesrc=d={d}:c=white:a=0.5:r={S},bandpass=f=3800:w=3000,tremolo=f=15:d=0.45,"
                f"afade=t=in:d=0.3,afade=t=out:st={d-0.4:.2f}:d=0.4")
    if kind == "cao":  # chuột cào tường
        return (f"anoisesrc=d={d}:c=white:a=0.6:r={S},highpass=f=3200,tremolo=f=11:d=1.0,"
                f"afade=t=in:d=0.2,afade=t=out:st={d-0.4:.2f}:d=0.4")
    if kind == "ghe":  # ghế kéo lê
        return (f"anoisesrc=d={d}:c=brown:a=0.9:r={S},bandpass=f=230:w=160,tremolo=f=4:d=0.6,"
                f"afade=t=in:d=0.5,afade=t=out:st={d-0.3:.2f}:d=0.3")
    if kind == "dong_ho":  # tích tắc
        return (f"aevalsrc='exp(-220*mod(t,1))*(random(0)-0.5)+0.6*exp(-220*mod(t+0.5,1))*(random(1)-0.5)':d={d}:s={S},"
                f"highpass=f=1500,lowpass=f=5000")
    if kind == "tho":  # hơi thở / thì thầm gió
        return (f"anoisesrc=d={d}:c=pink:a=0.6:r={S},bandpass=f=3600:w=2600,tremolo=f=0.5:d=0.8,"
                f"afade=t=in:d={d/2:.2f},afade=t=out:st={d/2:.2f}:d={d/2:.2f}")
    if kind == "chuong":  # ánh sáng dịu, hợp âm ngân
        return (f"aevalsrc='0.3*(sin(2*PI*523*t)+0.8*sin(2*PI*784*t)+0.6*sin(2*PI*1047*t))*sin(PI*t/{d})':d={d}:s={S},"
                f"aecho=0.8:0.6:120|260:0.4|0.25")
    if kind == "go":  # một nhát gõ tường
        return (f"aevalsrc='exp(-34*t)*(0.95*sin(2*PI*({90*v}-60*t)*t)+0.45*sin(2*PI*205*t)*exp(-22*t)+0.25*sin(2*PI*337*t)*exp(-38*t))"
                f"+0.5*exp(-420*t)*(random(0)-0.5)':d=0.6:s={S},aecho=0.8:0.55:23|47|95|180:0.45|0.3|0.2|0.12")
    if kind == "giu_dien":  # đèn tắt: tiếng thụp rồi lặng
        return (f"aevalsrc='exp(-18*t)*sin(2*PI*70*t)+0.4*exp(-300*t)*(random(0)-0.5)':d=0.6:s={S},lowpass=f=900")
    raise ValueError(kind)


# (chương, cảnh, giây sau khi cảnh bắt đầu hoặc từ neo, loại, thời lượng, mức dB, neo)
# neo = ("từ", lần thứ) tìm trong lời của cảnh; khi có neo thì "giây" là độ lệch tính từ từ đó.
CUES = [
    (1, 1, 0.4, "banh_xe", 6.0, -30, None), (1, 1, 6.8, "ding", 1.3, -34, None),
    (1, 3, 7.0, "gio", 5.0, -33, None),
    (1, 5, 6.0, "dong_ho", 5.0, -36, None), (1, 6, 0.0, "tim", 9.0, -30, None),
    (1, 7, 0.0, "buoc", 0, -30, "steps5"), (1, 8, 0.6, "rot", 3.0, -34, None),
    (1, 10, 4.0, "tho", 6.0, -33, None),
    (1, 11, 0.0, "go", 0, -26, ("coc", 1)), (1, 11, 0.0, "go", 0, -27, ("coc", 2)), (1, 11, 0.0, "go", 0, -26, ("coc", 3)),
    (1, 12, 0.0, "buoc", 0, -28, "run5"),
    (1, 15, 0.0, "go", 0, -26, ("ba", 1)),
    (2, 1, 0.0, "tho", 4.0, -40, None), (2, 3, 6.0, "ding", 1.3, -34, None),
    (2, 5, 0.0, "go", 0, -27, ("dot", 1)), (2, 6, 4.0, "vo_vo", 4.0, -34, None), (2, 6, 7.5, "tho", 3.0, -32, None),
    (2, 7, 5.0, "tim", 6.0, -31, None), (2, 8, 0.0, "tho", 6.0, -32, None),
    (2, 10, 1.0, "rot", 3.0, -34, None), (2, 12, 3.0, "go", 0, -28, ("ba", 1)),
    (2, 14, 6.5, "ghe", 3.0, -30, None), (2, 15, 0.5, "keu_cua", 1.6, -33, None),
    (3, 2, 0.0, "gio", 8.0, -36, None), (3, 5, 0.0, "tho", 5.0, -38, None),
    (3, 7, 3.0, "cao", 3.5, -34, None), (3, 12, 0.0, "tho", 6.0, -34, None),
    (3, 13, 0.0, "vo_vo", 3.0, -32, None), (3, 13, 2.5, "giu_dien", 0.6, -30, None), (3, 13, 4.0, "buoc", 0, -28, "run4"),
    (3, 14, 6.5, "go", 0, -27, ("ba", 1)), (3, 15, 0.0, "tho", 6.0, -34, None),
    (4, 1, 0.0, "set", 3.5, -32, None), (4, 6, 0.0, "buoc", 0, -30, "steps4"),
    (4, 7, 3.0, "tim", 8.0, -31, None),
    (4, 8, 0.0, "go", 0, -26, ("coc", 1)), (4, 9, 0.0, "go", 0, -26, ("coc", 1), 1.1),
    (4, 10, 0.0, "go", 0, -26, ("ba", 1)), (4, 10, 3.0, "keu_cua", 1.6, -33, None), (4, 10, 4.6, "gio", 5.0, -33, None),
    (4, 11, 0.0, "chuong", 8.0, -33, None),
    (4, 13, 0.0, "gio", 6.0, -38, None), (4, 15, 0.0, "go", 0, -27, ("ba", 1)), (4, 15, 7.0, "tho", 4.0, -32, None),
]


# Tiếng ngắn, dồn (gõ, bước, chuông, sấm) cần đỉnh cao hơn tiếng nền dài mới nghe rõ dưới giọng; trung bình vẫn nhỏ hơn giọng hơn 12 dB.
BOOST = {"go": 19, "buoc": 15, "ding": 17, "giu_dien": 21, "keu_cua": 17, "set": 21, "ghe": 12, "cao": 14, "vo_vo": 14,
         "chuong": 13, "rot": 12, "tim": 8, "tho": 7, "gio": 7, "banh_xe": 12, "dong_ho": 12}


def scene_window(times, n):
    scenes = times["canh"]
    cur = next(c for c in scenes if c["no"] == n)
    return cur["tu"], cur["den"]


def find(words, start, end, token, nth):
    count = 0
    for w in words:
        if start - 0.05 <= w["s"] < end and plain(w["w"]) == token:
            count += 1
            if count == nth:
                return w["s"]
    return None


def track(number):
    times = json.load(open(D + "thoi-gian.json", encoding="utf-8"))[number - 1]
    words = json.load(open(f"{D}giong/chuong{number}-tu.json", encoding="utf-8"))
    parts = []  # (giây trong video, loại, thời lượng, dB, hệ số)
    missing = []
    for cue in CUES:
        if cue[0] != number:
            continue
        _, scene, offset, kind, d, db, anchor = cue[:7]
        pitch = cue[7] if len(cue) > 7 else 1.0
        start, end = scene_window(times, scene)
        if isinstance(anchor, tuple):
            at = find(words, start, end, anchor[0], anchor[1])
            if at is None:
                missing.append((scene, anchor))
                at = start + 4
            at += offset
        else:
            at = start + offset
        if anchor in ("steps5", "steps4", "run5", "run4"):
            n = int(anchor[-1])
            gap = 0.62 if anchor.startswith("steps") else 0.33
            for i in range(n):
                parts.append((COVER + at + i * gap, "buoc", 0.3, db + BOOST["buoc"], 1 + 0.06 * ((i % 2) - 0.5)))
        else:
            parts.append((COVER + at, kind, d, db + BOOST.get(kind, 0), pitch))
    return parts, missing


def build(number):
    parts, missing = track(number)
    source = f"{D}giong/video-chuong{number}-nhac.mp4"
    target = f"{D}giong/video-chuong{number}-sfx.mp4"
    chains = []
    for i, (at, kind, d, db, v) in enumerate(parts):
        ms = round(at * 1000)
        chains.append(f"{sources(kind, d, v)},volume={db}dB,adelay={ms}|{ms}[c{i}]")
    inputs = "".join(f"[c{i}]" for i in range(len(parts)))
    graph = ";".join(chains) + f";{inputs}amix=inputs={len(parts)}:normalize=0[sfx];[0:a][sfx]amix=inputs=2:normalize=0:duration=first[a]"
    script = f"{D}sfx/sfx{number}.txt"
    open(script, "w", encoding="utf-8").write(graph)
    run = subprocess.run([EXE, "-y", "-i", source, "-/filter_complex", script, "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", target], capture_output=True, text=True, errors="replace")
    if run.returncode:
        print(run.stderr[-1500:])
        raise SystemExit(1)
    print("xong", number, len(parts), "tiếng", "| không thấy neo:" if missing else "", missing or "", flush=True)


for n in [int(x) for x in sys.argv[1:]] or [1, 2, 3, 4]:
    build(n)
