"""Âm thanh phụ lớp 2 cho phim ben-tuong: nền phòng theo cảnh, tiếng động thêm, giọng xuyên tường/loa dựng từ chính lời đọc.

Chạy: PYTHONPATH=. python phan-tich-ngach-moi/am-thanh-phu2.py [chương ...]
Dùng lại CUES lớp 1 của am-thanh-phu.py. Đọc video-chuongN-nhac.mp4, ghi video-chuongN-sfx2.mp4 (hình giữ nguyên).
Câu "xuyên tường": ngay trong giọng đọc, đoạn đó được bóp tiếng (lowpass), thêm bản vang ướt trễ nhẹ, để nghe như vọng qua lớp thạch cao.
"""
import json, re, subprocess, sys
src = open("phan-tich-ngach-moi/am-thanh-phu.py", encoding="utf-8").read()
src = src[:src.index("for n in [int(x)")]
exec(compile(src, "am-thanh-phu.py", "exec"))   # nạp EXE, D, COVER, S, plain, sources, CUES, BOOST, scene_window, find, track

# ---- nguồn mới --------------------------------------------------------------
NOTES = [(293, 0.0, 0.55), (329, 0.55, 1.05), (392, 1.1, 1.8), (329, 1.8, 2.3), (293, 2.3, 2.85), (392, 3.0, 3.6), (440, 3.6, 4.3), (392, 4.3, 5.2)]


def lullaby(low=False):
    mult = 0.5 if low else 1.0
    terms = []
    for f, a, b in NOTES:
        f *= mult
        terms.append(f"between(t,{a},{b})*sin(PI*(t-{a})/{b-a})*(sin(2*PI*{f}*t+2.2*sin(2*PI*5.2*t))+0.45*sin(2*PI*{2*f}*t+1.5*sin(2*PI*5.2*t)))")
    return f"aevalsrc='0.4*({'+'.join(terms)})':d=5.4:s={S}"


def more(kind, d, v=1.0):
    if kind == "bed_hl":   # hành lang: tiếng ù đèn + hơi gió
        return (f"aevalsrc='0.10*sin(2*PI*100*t)*(1+0.3*sin(2*PI*0.3*t))+0.05*sin(2*PI*200*t)':d={d}:s={S},"
                f"lowpass=f=600,afade=t=in:d=0.5,afade=t=out:st={d-0.5:.2f}:d=0.5")
    if kind == "bed_phong":  # phòng ban đêm: nền rất thấp và xa xa tiếng thành phố
        return (f"anoisesrc=d={d}:c=brown:a=0.5:r={S},lowpass=f=160,afade=t=in:d=0.6,afade=t=out:st={d-0.6:.2f}:d=0.6")
    if kind == "bed_sanh":   # sảnh/quán: xì xào xa
        return (f"anoisesrc=d={d}:c=pink:a=0.5:r={S},bandpass=f=700:w=900,tremolo=f=2.3:d=0.55,"
                f"afade=t=in:d=0.6,afade=t=out:st={d-0.6:.2f}:d=0.6")
    if kind == "phim":     # gõ bàn phím
        return (f"aevalsrc='if(gt(random(0),0.9996),1,0)*2*(random(1)-0.5)':d={d}:s={S},highpass=f=900,lowpass=f=6000,"
                f"aecho=0.8:0.4:8:0.5,afade=t=out:st={d-0.4:.2f}:d=0.4")
    if kind == "bip":
        return f"aevalsrc='0.5*sin(2*PI*1000*t)*lt(mod(t,0.5),0.14)':d=1.0:s={S}"
    if kind == "chen":     # ly/tách chạm nhau
        return f"aevalsrc='exp(-38*t)*(sin(2*PI*3100*t)+0.6*sin(2*PI*4700*t))':d=0.5:s={S},aecho=0.7:0.4:40:0.3"
    if kind == "tua":      # tua nhanh tệp ghi âm
        return f"aevalsrc='0.4*sin(2*PI*(400+1800*t/1.2)*t)':d=1.2:s={S},tremolo=f=28:d=0.8,afade=t=out:st=0.9:d=0.3"
    if kind == "cua_sap":
        return (f"aevalsrc='exp(-12*t)*sin(2*PI*(75-35*t)*t)+0.5*exp(-300*t)*(random(0)-0.5)':d=0.8:s={S},"
                f"aecho=0.8:0.5:60|150:0.4|0.2")
    if kind == "ru":       # ngân nga câu ru, rõ
        return lullaby() + ",lowpass=f=1800,aecho=0.8:0.6:70|160:0.35|0.2"
    if kind == "ru_tuong":  # tiếng ru vọng qua tường: thấp, khàn, lạnh
        return (lullaby(low=True) + ",lowpass=f=650,aecho=0.8:0.7:110|240|480:0.5|0.35|0.2")
    if kind == "buoc_chan_tran":
        return f"aevalsrc='exp(-40*t)*sin(2*PI*90*t)':d=0.25:s={S},lowpass=f=500"
    if kind == "sap":      # mở/đóng khóa
        return f"aevalsrc='exp(-90*t)*(random(0)-0.5)+0.6*exp(-50*(t-0.07))*sin(2*PI*1800*t)*gte(t,0.07)':d=0.3:s={S},highpass=f=700"
    raise ValueError(kind)


_old_sources = sources
def sources(kind, d=1.0, v=1.0):
    try:
        return more(kind, d, v)
    except ValueError:
        return _old_sources(kind, d, v)


BOOST.update({"bed_hl": 4, "bed_phong": 12, "bed_sanh": 6, "phim": 14, "bip": 6, "chen": 12, "tua": 8, "cua_sap": 18,
              "ru": 26, "ru_tuong": 32, "buoc_chan_tran": 14, "sap": 14})

# ---- nền theo cảnh (chương: cảnh -> loại) ----------------------------------
BEDS = {
    1: {1: "bed_hl", 2: "bed_hl", 3: "bed_hl", 4: "bed_phong", 5: "bed_phong", 6: "bed_phong", 7: "bed_hl", 8: "bed_sanh",
        9: "bed_phong", 10: "bed_phong", 11: "bed_phong", 12: "bed_hl", 13: "bed_hl", 14: "bed_phong", 15: "bed_phong"},
    2: {1: "bed_sanh", 2: "bed_sanh", 3: "bed_sanh", 4: "bed_phong", 5: "bed_phong", 6: "bed_phong", 7: "bed_phong", 8: "bed_phong",
        9: "bed_phong", 10: "bed_sanh", 11: "bed_sanh", 12: "bed_sanh", 13: "bed_phong", 14: "bed_hl", 15: "bed_hl"},
    3: {1: "bed_phong", 2: "bed_phong", 3: "bed_phong", 4: "bed_sanh", 5: "bed_sanh", 6: "bed_sanh", 7: "bed_sanh", 8: "bed_sanh",
        9: "bed_phong", 10: "bed_phong", 11: "bed_phong", 12: "bed_phong", 13: "bed_hl", 14: "bed_hl", 15: "bed_hl"},
    4: {1: "bed_hl", 2: "bed_hl", 3: "bed_phong", 4: "bed_phong", 5: "bed_sanh", 6: "bed_hl", 7: "bed_phong", 8: "bed_phong",
        9: "bed_phong", 10: "bed_hl", 11: "bed_phong", 12: "bed_phong", 13: "bed_phong", 14: "bed_sanh", 15: "bed_hl"},
}
BED_DB = {"bed_hl": -34, "bed_phong": -35, "bed_sanh": -36}

# ---- cue thêm (chương, cảnh, giây từ đầu cảnh, loại, thời lượng, dB, neo) ----
EXTRA = [
    (1, 4, 0.8, "phim", 5.5, -34, None), (1, 4, 6.8, "bip", 1.0, -34, None),
    (1, 5, 3.0, "ru", 5.4, -36, None), (1, 6, 1.0, "ru_tuong", 5.4, -35, None),
    (1, 7, 7.5, "bip", 1.0, -50, None),
    (1, 8, 4.0, "chen", 0.5, -36, None), (1, 8, 9.5, "chen", 0.5, -38, None),
    (1, 9, 5.5, "bip", 1.0, -34, None),
    (1, 12, 0.0, "cua_sap", 0.8, -33, None), (1, 12, 5.0, "bip", 1.0, -36, None),
    (1, 14, 1.0, "tua", 1.2, -34, None), (1, 14, 4.5, "tua", 1.2, -34, None),
    (1, 15, 2.0, "tho", 4.0, -36, None),
    (2, 1, 3.0, "chen", 0.5, -36, None), (2, 1, 7.0, "chen", 0.5, -38, None),
    (2, 2, 1.0, "tua", 1.2, -36, None),
    (2, 3, 2.0, "ding", 1.3, -42, None),
    (2, 4, 4.0, "go", 0, -40, None),
    (2, 6, 6.5, "tho", 4.0, -30, None),
    (2, 7, 0.5, "bip", 1.0, -36, None), (2, 9, 4.0, "tim", 6.0, -31, None),
    (2, 10, 5.0, "chen", 0.5, -36, None), (2, 10, 7.0, "rot", 3.0, -36, None),
    (2, 14, 2.5, "sap", 0.3, -31, None), (2, 14, 3.4, "sap", 0.3, -33, None),
    (2, 15, 6.0, "buoc_chan_tran", 0, -30, "steps4"),
    (3, 1, 3.0, "buoc", 0, -34, "steps4"), (3, 3, 5.0, "dong_ho", 5.0, -38, None),
    (3, 4, 6.0, "chen", 0.5, -36, None), (3, 6, 0.5, "cua_sap", 0.8, -34, None),
    (3, 7, 6.0, "dong_ho", 5.0, -36, None), (3, 10, 1.0, "tho", 4.0, -34, None),
    (3, 11, 5.0, "sap", 0.3, -31, None), (3, 12, 0.0, "vo_vo", 4.0, -36, None),
    (3, 15, 0.5, "tim", 7.0, -32, None),
    (4, 2, 2.0, "tho", 4.0, -36, None), (4, 5, 6.0, "chen", 0.5, -38, None),
    (4, 7, 0.0, "tim", 9.0, -33, None), (4, 8, 4.0, "tho", 4.0, -34, None),
    (4, 9, 7.0, "vo_vo", 2.5, -32, None), (4, 9, 8.5, "giu_dien", 0.6, -30, None),
    (4, 11, 0.5, "chuong", 8.0, -36, None), (4, 12, 3.0, "chuong", 7.0, -40, None),
    (4, 14, 4.0, "chen", 0.5, -40, None),
    (4, 15, 1.5, "tho", 4.0, -32, None),
]

# ---- giọng xuyên tường / qua loa (chương, cảnh, cụm bắt đầu, cụm kết thúc, kiểu) ----
VOICE_FX = [
    (1, 15, "oi co ai o do khong", "o do khong", "tuong"),
    (1, 10, "mot hai ba", "mot hai ba", "khan_sau"),
    (2, 8, "minh so qua minh so qua", "so qua", "tuong"),
    (2, 12, "co ai o do khong", "o do khong", "tuong"),
    (3, 12, "neu ai nghe duoc dia nay", "minh", "loa"),
    (4, 7, "co ai o do khong", "o do khong", "tuong"),
    (4, 15, "co ai o do khong", "o do khong", "tuong"),
]


def phrase_span(words, a, b, first, last):
    toks = [(plain(w["w"]), w) for w in words if a - 0.05 <= w["s"] < b]
    seq = first.split()
    for i in range(len(toks) - len(seq) + 1):
        if [t for t, _ in toks[i:i + len(seq)]] == seq:
            tail = last.split()
            for j in range(i + len(seq) - len(tail), len(toks) - len(tail) + 1):
                if [t for t, _ in toks[j:j + len(tail)]] == tail:
                    return toks[i][1]["s"], toks[j + len(tail) - 1][1]["e"]
    return None


def build2(number):
    times = json.load(open(D + "thoi-gian.json", encoding="utf-8"))[number - 1]
    words = json.load(open(f"{D}giong/chuong{number}-tu.json", encoding="utf-8"))
    parts, notes = track(number)[0], []
    # nền từng cảnh
    for sc in times["canh"]:
        kind = BEDS[number].get(sc["no"])
        if kind:
            d = round(sc["den"] - sc["tu"] + 0.8, 2)
            parts.append((COVER + sc["tu"] - 0.2, kind, d, BED_DB[kind] + BOOST[kind], 1.0))
    # cue thêm
    for ch, scene, off, kind, d, db, anchor in EXTRA:
        if ch != number:
            continue
        start = scene_window(times, scene)[0]
        if anchor in ("steps4",):
            for i in range(4):
                parts.append((COVER + start + off + i * 0.66, kind, 0.3, db + BOOST.get(kind, 0), 1 + 0.05 * ((i % 2) - 0.5)))
        else:
            parts.append((COVER + start + off, kind, d, db + BOOST.get(kind, 0), 1.0))
    chains, labels = [], []
    for i, (at, kind, d, db, v) in enumerate(parts):
        ms = round(at * 1000)
        chains.append(f"{sources(kind, d, v)},volume={db}dB,adelay={ms}|{ms}[c{i}]")
        labels.append(f"[c{i}]")
    # giọng xuyên tường, dựng từ chính lời đọc
    fx = []
    for ch, scene, first, last, mode in VOICE_FX:
        if ch != number:
            continue
        a, b = scene_window(times, scene)
        span = phrase_span(words, a, b, first, last)
        if not span:
            notes.append((scene, first)); continue
        fx.append((span[0] + COVER, span[1] + COVER, mode, scene))
    main = "[0:a]"
    window_filters = []
    wet_chains = []
    for k, (s0, s1, mode, scene) in enumerate(fx):
        if mode == "tuong":
            window_filters.append(f"lowpass=f=1000:enable='between(t,{s0-0.03:.2f},{s1+0.05:.2f})'")
            window_filters.append(f"volume=1.6:enable='between(t,{s0-0.03:.2f},{s1+0.05:.2f})'")
            wet_chains.append((f"atrim={s0-0.02:.2f}:{s1+0.05:.2f},asetpts=PTS-STARTPTS,lowpass=f=900,highpass=f=120,"
                               f"aecho=0.8:0.7:90|210|420:0.5|0.35|0.2,volume=8,adelay={round((s0+0.18)*1000)}|{round((s0+0.18)*1000)}"))
        elif mode == "loa":
            window_filters.append(f"highpass=f=350:enable='between(t,{s0-0.03:.2f},{s1+0.05:.2f})'")
            window_filters.append(f"lowpass=f=3600:enable='between(t,{s0-0.03:.2f},{s1+0.05:.2f})'")
            wet_chains.append((f"atrim={s0:.2f}:{s1:.2f},asetpts=PTS-STARTPTS,highpass=f=300,lowpass=f=3200,aecho=0.7:0.5:70:0.3,volume=1.2,"
                               f"adelay={round((s0+0.1)*1000)}|{round((s0+0.1)*1000)}"))
            parts.append((s0, "cao", s1 - s0, -48 + BOOST["cao"], 1.0))
            chains.append(f"{sources('cao', s1 - s0)},volume={-48 + BOOST['cao']}dB,adelay={round(s0*1000)}|{round(s0*1000)}[c{len(parts)-1}]")
            labels.append(f"[c{len(parts)-1}]")
        else:  # khàn_sau: bản khàn, thấp giọng, vang sau lời đọc
            t0 = next(w["s"] for w in words if scene_window(times, scene)[0] <= w["s"] < scene_window(times, scene)[1] and plain(w["w"]) == "roi") + COVER + 0.6
            wet_chains.append((f"atrim={s0:.2f}:{s1:.2f},asetpts=PTS-STARTPTS,asetrate=44100*0.82,aresample=44100,lowpass=f=1300,highpass=f=120,"
                               f"aecho=0.8:0.7:100|230|460:0.5|0.35|0.2,volume=9,adelay={round(t0*1000)}|{round(t0*1000)}"))
    split = f"[0:a]asplit={1+len(wet_chains)}[m]" + "".join(f"[w{i}]" for i in range(len(wet_chains))) if wet_chains else "[0:a]anull[m]"
    graph = ";".join(chains) + ";" + split + ";"
    graph += f"[m]{','.join(window_filters) if window_filters else 'anull'}[mm];"
    for i, w in enumerate(wet_chains):
        graph += f"[w{i}]{w}[x{i}];"
    allin = "[mm]" + "".join(labels) + "".join(f"[x{i}]" for i in range(len(wet_chains)))
    n_in = 1 + len(labels) + len(wet_chains)
    graph += f"{allin}amix=inputs={n_in}:normalize=0:duration=first,alimiter=limit=0.95[a]"
    script = f"{D}sfx/sfx2-{number}.txt"
    open(script, "w", encoding="utf-8").write(graph)
    source = f"{D}giong/video-chuong{number}-nhac.mp4"
    target = f"{D}giong/video-chuong{number}-sfx2.mp4"
    run = subprocess.run([EXE, "-y", "-i", source, "-/filter_complex", script, "-map", "0:v", "-map", "[a]",
                          "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", target], capture_output=True, text=True, errors="replace")
    if run.returncode:
        print(run.stderr[-1800:]); raise SystemExit(1)
    print("xong", number, len(parts), "tiếng,", len(fx), "câu xuyên tường", "| không thấy:" if notes else "", notes or "", flush=True)


for n in [int(x) for x in sys.argv[1:]] or [1, 2, 3, 4]:
    build2(n)
