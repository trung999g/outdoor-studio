"""Am thanh phu cho phim dai bua-com-chieu (Sao Mai): moi tieng dong trong loi ke duoc dat DUNG vao tu dang noi, dung so lan duoc nhac.

Chay (cwd = outdoor-studio): PYTHONPATH=. python phan-tich-ngach-moi/am-thanh-bua.py [chuong ...]
Doc stories/bua-com-chieu/giong/video-chuongN-nhac.mp4, ghi video-chuongN-sfx2.mp4 (hinh giu nguyen).
Moc: thoi-gian.json (canh) + chuongN-tu.json (tu, giay). Cue gan voi tu: (chuong, canh, loai, tu, lan_thu, lech_giay, thoi_luong, dB, he_so, lap, khoang_cach).
Cac cau thi tham (con an com chua...) duoc dung tu chinh giong doc: bop tieng, vang uot, tre nhe.
"""
import json, re, subprocess, sys, unicodedata
import imageio_ffmpeg

EXE = imageio_ffmpeg.get_ffmpeg_exe()
D = "stories/bua-com-chieu/"
COVER = 2.5
S = 44100


def plain(word):
    word = unicodedata.normalize("NFD", word.lower().replace("đ", "d"))
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in word if unicodedata.category(c) != "Mn"))


def sources(kind, d=1.0, v=1.0):
    if kind == "phong":  # nen phong ban trua: rat thap
        return (f"anoisesrc=d={d}:c=brown:a=0.5:r={S},lowpass=f=220,afade=t=in:d=1.5,afade=t=out:st={d-1.5:.2f}:d=1.5")
    if kind == "gio":
        return (f"anoisesrc=d={d}:c=pink:a=0.6:r={S},bandpass=f=650:w=450,tremolo=f=0.4:d=0.7,"
                f"afade=t=in:d={d/3:.2f},afade=t=out:st={2*d/3:.2f}:d={d/3:.2f}")
    if kind == "buoc":
        return (f"aevalsrc='exp(-26*t)*sin(2*PI*({125*v}-70*t)*t)+0.5*exp(-170*t)*(random(0)-0.5)':d=0.3:s={S},lowpass=f=1100,"
                f"aecho=0.7:0.4:45|110:0.3|0.15")
    if kind == "keu_cua":
        return (f"aevalsrc='0.5*sin(2*PI*(300+55*sin(2*PI*6*t)-70*t)*t)*sin(PI*t/{d})':d={d}:s={S},"
                f"bandpass=f=900:w=1200,aecho=0.6:0.4:60:0.25")
    if kind == "tim":
        return (f"aevalsrc='(exp(-34*mod(t,0.95))*sin(2*PI*58*t)+0.75*exp(-34*mod(t+0.72,0.95))*sin(2*PI*50*t))*min(1,t*2)':d={d}:s={S},"
                f"afade=t=out:st={d-0.6:.2f}:d=0.6")
    if kind == "tho":
        return (f"anoisesrc=d={d}:c=pink:a=0.6:r={S},bandpass=f=3600:w=2600,tremolo=f=0.5:d=0.8,"
                f"afade=t=in:d={d/2:.2f},afade=t=out:st={d/2:.2f}:d={d/2:.2f}")
    if kind == "ghe":  # ghe keo lui
        return (f"anoisesrc=d={d}:c=brown:a=0.9:r={S},bandpass=f=230:w=160,tremolo=f=4:d=0.6,"
                f"afade=t=in:d=0.25,afade=t=out:st={max(d-0.3,0.1):.2f}:d=0.3")
    if kind == "dong_ho":
        return (f"aevalsrc='exp(-220*mod(t,1))*(random(0)-0.5)+0.6*exp(-220*mod(t+0.5,1))*(random(1)-0.5)':d={d}:s={S},"
                f"highpass=f=1500,lowpass=f=5000")
    if kind == "go":  # mot nhat go
        return (f"aevalsrc='exp(-34*t)*(0.95*sin(2*PI*({90*v}-60*t)*t)+0.45*sin(2*PI*205*t)*exp(-22*t)+0.25*sin(2*PI*337*t)*exp(-38*t))"
                f"+0.5*exp(-420*t)*(random(0)-0.5)':d=0.6:s={S},aecho=0.8:0.55:23|47|95|180:0.45|0.3|0.2|0.12")
    if kind == "giu_dien":
        return f"aevalsrc='exp(-18*t)*sin(2*PI*70*t)+0.4*exp(-300*t)*(random(0)-0.5)':d=0.6:s={S},lowpass=f=900"
    if kind == "vo_vo":
        return (f"aevalsrc='0.5*sin(2*PI*100*t)+0.25*sin(2*PI*300*t)':d={d}:s={S},tremolo=f=17:d=0.95,"
                f"afade=t=in:d=0.1,afade=t=out:st={d-0.3:.2f}:d=0.3")
    if kind == "chia_khoa":  # chum chia khoa lanh canh
        return (f"aevalsrc='(exp(-30*mod(t,0.13))*(sin(2*PI*3300*t)+0.5*sin(2*PI*5100*t)))*lt(t,0.55)':d=0.7:s={S},highpass=f=1800,aecho=0.7:0.4:35:0.3")
    if kind == "chen":  # bat dia cham mat ban
        return (f"aevalsrc='exp(-52*t)*(sin(2*PI*2700*t)+0.6*sin(2*PI*4100*t))+0.35*exp(-300*t)*(random(0)-0.5)':d=0.5:s={S},"
                f"aecho=0.7:0.4:35|90:0.3|0.15")
    if kind == "dua_bat":  # dua cham thanh bat: hai tieng lach cach
        return (f"aevalsrc='(exp(-85*mod(t,0.17))*(sin(2*PI*3300*t)+0.45*sin(2*PI*5200*t)))*lt(t,0.34)':d=0.5:s={S},highpass=f=1500,aecho=0.7:0.35:30:0.25")
    if kind == "dua_dat":  # dua dat xuong ban
        return f"aevalsrc='exp(-120*t)*(sin(2*PI*2300*t)+0.5*sin(2*PI*3600*t))+0.3*exp(-400*t)*(random(0)-0.5)':d=0.3:s={S},highpass=f=1200"
    if kind == "dong_cua":  # dong cua so/tu: thup nhe
        return (f"aevalsrc='exp(-16*t)*sin(2*PI*95*t)+0.5*exp(-300*t)*(random(0)-0.5)':d=0.5:s={S},lowpass=f=1400,aecho=0.7:0.4:50:0.25")
    if kind == "khoa":  # khoa cua: cach cach
        return (f"aevalsrc='exp(-90*mod(t,0.22))*(sin(2*PI*2000*t)+0.4*sin(2*PI*3400*t))*lt(t,0.44)':d=0.6:s={S},highpass=f=900,aecho=0.7:0.3:25:0.2")
    if kind == "xao":  # xao nau tren chao
        return (f"anoisesrc=d={d}:c=white:a=0.5:r={S},bandpass=f=5200:w=4200,tremolo=f=28:d=0.5,"
                f"afade=t=in:d=0.4,afade=t=out:st={d-0.6:.2f}:d=0.6")
    if kind == "ting":  # thong bao tin nhan
        return f"aevalsrc='exp(-8*t)*(sin(2*PI*1568*t)+0.5*sin(2*PI*2349*t))':d=0.9:s={S},aecho=0.7:0.4:80:0.25"
    if kind == "rung":  # dien thoai rung
        return f"aevalsrc='0.6*sin(2*PI*170*t)*lt(mod(t,0.45),0.25)*lt(t,1.3)':d=1.4:s={S},lowpass=f=600,aecho=0.6:0.3:30:0.2"
    if kind == "reo":  # chuong dien thoai
        return (f"aevalsrc='0.4*(sin(2*PI*880*t)+sin(2*PI*960*t))*lt(mod(t,1.1),0.45)':d={d}:s={S},lowpass=f=3000,aecho=0.6:0.3:40:0.2")
    if kind == "go_phim":  # go ban phim / chat
        return (f"aevalsrc='exp(-260*mod(t,0.11))*(random(0)-0.5)*lt(mod(t,0.33),0.22)':d={d}:s={S},highpass=f=1500,lowpass=f=6500,volume=2")
    if kind == "tua":  # tua video: whine
        return f"aevalsrc='0.4*sin(2*PI*(400+1800*t)*t)*sin(PI*t/{d})':d={d}:s={S},aecho=0.6:0.3:50:0.2"
    if kind == "nhieu":  # hinh nhoe: nhieu dien tu
        return (f"anoisesrc=d={d}:c=white:a=0.6:r={S},highpass=f=1200,tremolo=f=40:d=0.7,"
                f"afade=t=in:d=0.2,afade=t=out:st={max(d-0.4,0.1):.2f}:d=0.4")
    if kind == "lau":  # lau ban
        return (f"anoisesrc=d={d}:c=pink:a=0.6:r={S},bandpass=f=1300:w=900,tremolo=f=3.2:d=0.8,"
                f"afade=t=in:d=0.3,afade=t=out:st={d-0.4:.2f}:d=0.4")
    if kind == "dung_cu":  # vac bo do nghe: lach cach kim loai
        return (f"aevalsrc='exp(-24*mod(t,0.19))*(sin(2*PI*1500*t)+0.5*sin(2*PI*2300*t))*lt(t,0.6)+0.4*exp(-18*t)*sin(2*PI*130*t)':d=0.8:s={S},highpass=f=100")
    if kind == "thud":  # quy xuong
        return f"aevalsrc='exp(-18*t)*sin(2*PI*70*t)+0.4*exp(-250*t)*(random(0)-0.5)':d=0.45:s={S},lowpass=f=700"
    if kind == "chep":  # chep mieng
        return f"aevalsrc='exp(-160*mod(t,0.18))*sin(2*PI*1100*t)*lt(t,0.3)':d=0.4:s={S},lowpass=f=2400"
    if kind == "run_dua":  # dua run trong tay
        return f"aevalsrc='exp(-70*mod(t,0.07))*sin(2*PI*2900*t)*lt(t,{d})':d={d}:s={S},highpass=f=1500,afade=t=out:st={max(d-0.3,0.1):.2f}:d=0.3"
    if kind == "khoc":  # khoc khe
        return (f"anoisesrc=d={d}:c=pink:a=0.5:r={S},bandpass=f=1400:w=1100,tremolo=f=4.5:d=0.9,"
                f"afade=t=in:d={d/3:.2f},afade=t=out:st={2*d/3:.2f}:d={d/3:.2f}")
    if kind == "quat":  # quat tran
        return (f"anoisesrc=d={d}:c=brown:a=0.8:r={S},lowpass=f=420,tremolo=f=5.5:d=0.55,afade=t=in:d=0.8,afade=t=out:st={d-0.8:.2f}:d=0.8")
    if kind == "giay":  # giay sot soat
        return (f"anoisesrc=d={d}:c=white:a=0.5:r={S},bandpass=f=4300:w=3000,tremolo=f=22:d=0.7,"
                f"afade=t=in:d=0.15,afade=t=out:st={d-0.3:.2f}:d=0.3")
    if kind == "tho_dai":  # tieng tho dai: vao nhanh, xep dan
        return (f"anoisesrc=d={d}:c=pink:a=0.9:r={S},bandpass=f=1000:w=1500,volume='min(t/0.3,1)*exp(-1.3*max(t-0.3,0))':eval=frame")
    if kind == "cuoi":  # cuoi khe, vai nhip hoi
        return (f"anoisesrc=d={d}:c=pink:a=0.9:r={S},bandpass=f=900:w=1400,volume='lt(mod(t,0.24),0.13)*sin(PI*mod(t,0.24)/0.13)':eval=frame")
    if kind == "sut":  # hit mui / sut sit
        return (f"anoisesrc=d={d}:c=white:a=0.9:r={S},bandpass=f=2600:w=2200,volume='lt(mod(t,0.35),0.12)*sin(PI*mod(t,0.35)/0.12)':eval=frame")
    raise ValueError(kind)



# ---- hieu chuan muc: moi loai am duoc dua ve muc tieu tuyet doi (giong trung binh khoang -16 dB) ----
import math, struct
TARGET = {  # ("rms"|"peak", dB): rms tinh tren doan co tieng; transient tinh theo dinh
    "phong": ("rms", -40), "gio": ("rms", -33), "tho": ("rms", -29), "tho_dai": ("peak", -11), "cuoi": ("peak", -21), "sut": ("peak", -19),
    "xao": ("rms", -30), "nhieu": ("rms", -30), "lau": ("rms", -30), "giay": ("rms", -29), "quat": ("rms", -32), "khoc": ("rms", -29),
    "tim": ("rms", -30), "vo_vo": ("rms", -28), "dong_ho": ("peak", -22), "reo": ("rms", -29), "rung": ("rms", -28), "go_phim": ("rms", -30), "tua": ("rms", -30),
    "keu_cua": ("rms", -28), "ghe": ("rms", -27),
    "go": ("peak", -8), "buoc": ("peak", -13), "giu_dien": ("peak", -9), "chia_khoa": ("peak", -15), "chen": ("peak", -13), "dua_bat": ("peak", -12),
    "dua_dat": ("peak", -14), "dong_cua": ("peak", -12), "khoa": ("peak", -14), "ting": ("peak", -15), "thud": ("peak", -10), "chep": ("peak", -14),
    "run_dua": ("peak", -14), "dung_cu": ("peak", -13),
}
_CACHE = {}


def gain(kind, d, v):
    key = (kind, 20.0 if kind == "phong" else round(d, 1), round(v, 2))
    if key in _CACHE:
        return _CACHE[key]
    dd = key[1]
    run = subprocess.run([EXE, "-v", "error", "-filter_complex", f"{sources(kind, dd, v)}[a]", "-map", "[a]", "-ac", "1", "-ar", "44100", "-f", "s16le", "-"],
                         capture_output=True)
    raw = run.stdout
    xs = struct.unpack("<%dh" % (len(raw) // 2), raw[:len(raw) // 2 * 2])
    peak = max(abs(x) for x in xs) / 32768 or 1e-6
    mode, target = TARGET[kind]
    if mode == "peak":
        cur = 20 * math.log10(peak)
    else:
        active = [x / 32768 for x in xs if abs(x) / 32768 > 0.05 * peak]
        cur = 20 * math.log10(math.sqrt(sum(a * a for a in active) / max(1, len(active))) or 1e-6)
    _CACHE[key] = target - cur
    return _CACHE[key]

# do lon bu: tieng ngan can dinh cao hon de nghe ro duoi giong, trung binh van nho hon giong hon 12 dB
BOOST = {"go": 19, "buoc": 15, "giu_dien": 21, "keu_cua": 17, "ghe": 14, "vo_vo": 14, "chia_khoa": 18, "chen": 17, "dua_bat": 20,
         "dua_dat": 18, "dong_cua": 17, "khoa": 18, "xao": 11, "ting": 15, "rung": 15, "reo": 12, "go_phim": 12, "tua": 12,
         "nhieu": 12, "lau": 12, "dung_cu": 16, "thud": 18, "chep": 20, "run_dua": 18, "khoc": 8, "quat": 7, "giay": 13,
         "tim": 8, "tho": 7, "gio": 7, "dong_ho": 12, "phong": 4}

# (chuong, canh, loai, tu_neo, lan_thu, lech, thoi_luong, dB, he_so, so_lan, khoang_cach)
# lech: giay tinh tu thoi diem tu neo bat dau; so_lan: lap lai (vd 5 cai ghe = 5 lan keo)
C = []


def cue(ch, sc, kind, token, nth=1, off=0.0, d=0.5, db=-33, v=1.0, times=1, gap=0.6):
    C.append((ch, sc, kind, token, nth, off, d, db, v, times, gap))


# ---- Chuong 1 ----
cue(1, 1, "gio", "dung", 1, 0.0, 6.0, -38)
cue(1, 2, "chia_khoa", "chieu", 1, 0.0, 0.7, -34)
cue(1, 2, "buoc", "voi", 1, 0.0, 0.3, -31, 1.0, 5, 0.38)
cue(1, 3, "chen", "dia", 1, 0.0, 0.5, -33)
cue(1, 3, "dong_cua", "dong", 1, 0.0, 0.5, -34)
cue(1, 4, "xao", "nau", 1, 0.0, 3.0, -37)
cue(1, 4, "dua_bat", "an", 1, 0.0, 0.5, -33)
cue(1, 5, "ting", "camera", 1, 0.0, 0.9, -36)
cue(1, 5, "khoa", "khoa", 1, 0.0, 0.6, -33, 1.0, 2, 0.9)  # khoa cua hai vong
cue(1, 6, "rung", "dung", 1, 0.0, 1.4, -33)
cue(1, 6, "ghe", "lui", 1, 0.0, 1.0, -33)
cue(1, 7, "dua_dat", "dat", 1, 0.0, 0.3, -33)
cue(1, 8, "tua", "tua", 1, 0.0, 1.2, -36)
cue(1, 8, "nhieu", "nhoe", 1, 0.0, 2.4, -36)
cue(1, 8, "chen", "nam", 1, 0.0, 0.5, -34)
cue(1, 9, "chen", "up", 1, 0.0, 0.5, -33, 1.0, 3, 0.35)
cue(1, 9, "khoa", "khoa", 1, 0.0, 0.6, -33)
cue(1, 10, "nhieu", "nhoe", 1, 0.0, 2.4, -36)
cue(1, 10, "tho", "hoi", 1, 0.0, 3.0, -37)
cue(1, 11, "reo", "goi", 1, 0.0, 2.2, -36)
cue(1, 12, "chen", "dat", 1, 0.0, 0.5, -33)
cue(1, 12, "dua_dat", "cay", 1, 0.0, 0.3, -34)
cue(1, 12, "dua_bat", "cham", 1, 0.0, 0.5, -31)
cue(1, 13, "keu_cua", "mo", 1, 0.0, 1.4, -34)
cue(1, 13, "ghe", "lui", 1, 0.0, 1.0, -33)
cue(1, 14, "go", "go", 1, 0.0, 0.5, -27, 1.0, 3, 0.4)  # go cua ba Sau: mot loat ba nhat
cue(1, 15, "gio", "dung", 1, 0.0, 5.0, -38)
# ---- Chuong 2 ----
cue(2, 1, "tho_dai", "dai", 1, 0.15, 1.4, -30)
cue(2, 2, "gio", "nguoi", 1, 0.0, 5.0, -40)
cue(2, 3, "xao", "nau", 1, 0.0, 3.0, -37)
cue(2, 3, "reo", "goi", 1, 0.0, 2.2, -38)
cue(2, 4, "xao", "nau", 1, 0.0, 3.0, -37)
cue(2, 4, "chen", "dat", 1, 0.0, 0.5, -33)
cue(2, 5, "nhieu", "nhoe", 1, 0.0, 3.0, -35)
cue(2, 5, "ghe", "luy", 1, 0.0, 1.0, -33)
cue(2, 5, "dua_bat", "an", 1, 0.0, 0.5, -33)
cue(2, 6, "dung_cu", "vac", 1, 0.0, 0.8, -33)
cue(2, 7, "dua_bat", "cham", 1, 0.0, 0.5, -31)
cue(2, 9, "dua_bat", "an", 1, 0.0, 0.5, -33)
cue(2, 9, "dua_bat", "an", 2, 0.0, 0.5, -33)
cue(2, 9, "nhieu", "nhoe", 1, 0.0, 3.0, -36)
cue(2, 10, "dua_bat", "an", 1, 0.0, 0.5, -33)
cue(2, 11, "dua_bat", "an", 1, 0.0, 0.5, -34)
cue(2, 11, "dua_bat", "an", 2, 0.0, 0.5, -34)
cue(2, 12, "chep", "chep", 1, 0.0, 0.4, -31)
cue(2, 12, "dua_bat", "an", 1, 0.0, 0.5, -34)
cue(2, 13, "ghe", "ngoi", 1, 0.0, 1.0, -34)
cue(2, 13, "tho", "nong", 1, 0.0, 2.5, -36)
cue(2, 14, "tho", "thi", 1, 0.0, 3.0, -35)
cue(2, 15, "giay", "giay", 1, -0.1, 1.2, -34)
# ---- Chuong 3 ----
cue(3, 1, "gio", "va", 1, 0.0, 6.0, -40)
cue(3, 2, "go_phim", "viet", 1, 0.0, 1.8, -35)
cue(3, 2, "ting", "xem", 1, 0.0, 0.9, -34)
cue(3, 3, "go_phim", "go", 1, 0.0, 1.8, -35)
cue(3, 4, "reo", "goi", 1, 0.0, 2.2, -36)
cue(3, 5, "buoc", "xuong", 1, 0.0, 0.3, -31, 1.0, 4, 0.45)
cue(3, 9, "ting", "mua", 1, 0.0, 0.9, -34)
cue(3, 10, "xao", "nau", 1, 0.0, 3.0, -37)
cue(3, 11, "lau", "lau", 1, 0.0, 2.5, -35)
cue(3, 11, "ghe", "ke", 1, 0.3, 0.8, -33, 1.0, 5, 0.55)  # ke nam chiec ghe: dung 5 lan
cue(3, 11, "chen", "bat", 1, 0.0, 0.5, -34)
cue(3, 12, "vo_vo", "toi", 1, 0.0, 3.0, -34)
cue(3, 12, "giu_dien", "mat", 1, 0.0, 0.6, -29)
cue(3, 12, "giu_dien", "dung", 1, 0.0, 0.6, -30)
cue(3, 13, "keu_cua", "mo", 1, 0.0, 1.5, -33)
cue(3, 14, "tim", "khe", 1, 0.0, 6.0, -36)
cue(3, 15, "dong_ho", "dong", 1, 0.0, 5.5, -36)
# ---- Chuong 4 ----
cue(4, 1, "buoc", "chay", 1, 0.0, 0.3, -30, 1.0, 9, 0.3)
cue(4, 2, "buoc", "buoc", 1, 0.0, 0.3, -31, 1.0, 2, 0.5)
cue(4, 3, "dua_dat", "dua", 1, 0.0, 0.3, -35)
cue(4, 4, "thud", "quy", 1, 0.0, 0.45, -29)
cue(4, 5, "run_dua", "run", 1, 0.0, 1.4, -35)
cue(4, 5, "dua_dat", "dung", 1, 0.2, 0.3, -34)
cue(4, 6, "dua_bat", "gap", 1, 0.0, 0.5, -34)
cue(4, 6, "dua_bat", "gap", 2, 0.0, 0.5, -34)
cue(4, 7, "chen", "muong", 1, 0.0, 0.5, -37)
cue(4, 8, "dua_bat", "cham", 1, 0.0, 0.5, -31)
cue(4, 8, "quat", "quat", 1, 0.0, 4.2, -37)
cue(4, 8, "khoc", "khoc", 1, 0.0, 3.2, -35)
cue(4, 10, "dua_dat", "dat", 1, 0.0, 0.3, -33)
cue(4, 11, "dua_dat", "dat", 1, 0.0, 0.3, -34)
cue(4, 12, "xao", "nau", 1, 0.0, 3.0, -37)
cue(4, 14, "chen", "gop", 1, 0.0, 0.5, -34)
cue(4, 15, "ting", "bao", 1, 0.0, 0.9, -34)
cue(4, 15, "nhieu", "nhoe", 1, 0.0, 2.4, -36)
cue(4, 15, "ghe", "lui", 1, 0.0, 1.0, -33, 1.0, 2, 0.35)  # hai chiec ghe cung lui ra


# ---- bo sung sau kiem toan ----
cue(1, 1, "cuoi", "cuoi", 1, 0.0, 1.0, -30)
cue(1, 11, "cuoi", "cuoi", 1, 0.0, 0.8, -30)
cue(2, 6, "cuoi", "cuoi", 1, 0.0, 0.8, -30)
cue(2, 11, "tho", "non", 1, 0.0, 1.2, -30)
cue(3, 8, "sut", "nghe", 1, 0.0, 0.7, -30, 1.0, 1)
cue(3, 9, "sut", "nuoc", 1, 0.0, 0.7, -30)
cue(4, 1, "dung_cu", "sach", 1, 0.0, 0.8, -30)
cue(4, 6, "sut", "ngen", 1, 0.0, 0.7, -30)

# cau thi tham dung tu chinh giong doc: (chuong, canh, tu_dau, tu_cuoi, nth_cuoi)
WHISPER = [
    (2, 7, "co", "chua", 1),
    (2, 8, "tuan", "chua", 1),
    (2, 14, "ma", "tuan", 1),
    (4, 9, "cam", "an", 1),
]


def window(times, n):
    cur = next(c for c in times["canh"] if c["no"] == n)
    return cur["tu"], cur["den"]


def find(words, start, end, token, nth):
    count = 0
    for w in words:
        if start - 0.05 <= w["s"] < end and plain(w["w"]) == token:
            count += 1
            if count == nth:
                return w
    return None


def span(words, a, b, first, last, nth_last):
    i0 = next((i for i, w in enumerate(words) if a - 0.05 <= w["s"] < b and plain(w["w"]) == first), None)
    if i0 is None:
        return None
    hits = [w for w in words[i0:] if w["s"] < b + 0.5 and plain(w["w"]) == last]
    if len(hits) < nth_last:
        return None
    return words[i0]["s"], hits[nth_last - 1]["e"]


def build(number):
    times = json.load(open(D + "thoi-gian.json", encoding="utf-8"))[number - 1]
    words = json.load(open(f"{D}giong/chuong{number}-tu.json", encoding="utf-8"))
    parts, missing = [], []
    length = times["tong"] + COVER
    parts.append((0.0, "phong", length, 0, 1.0))
    for ch, sc, kind, token, nth, off, d, db, v, times_n, gap in C:
        if ch != number:
            continue
        a, b = window(times, sc)
        w = find(words, a, b, token, nth)
        if w is None:
            missing.append((sc, token, nth))
            continue
        for i in range(times_n):
            parts.append((COVER + w["s"] + off + i * gap, kind, d, 0, v * (1 + 0.05 * ((i % 2) - 0.5))))
    chains = []
    for i, (at, kind, d, db, v) in enumerate(parts):
        ms = round(at * 1000)
        chains.append(f"{sources(kind, d, v)},volume={gain(kind, d, v):.1f}dB,adelay={ms}|{ms}[c{i}]")
    fx = []
    for ch, sc, first, last, nl in WHISPER:
        if ch != number:
            continue
        a, b = window(times, sc)
        sp = span(words, a, b, first, last, nl)
        if sp is None:
            missing.append((sc, "WHISPER", first)); continue
        fx.append((sp[0] + COVER, sp[1] + COVER))
    wf, wet = [], []
    for s0, s1 in fx:
        wf.append(f"lowpass=f=1000:enable='between(t,{s0-0.03:.2f},{s1+0.05:.2f})'")
        wf.append(f"volume=1.6:enable='between(t,{s0-0.03:.2f},{s1+0.05:.2f})'")
        wet.append(f"atrim={s0-0.02:.2f}:{s1+0.05:.2f},asetpts=PTS-STARTPTS,lowpass=f=900,highpass=f=120,"
                   f"aecho=0.8:0.7:90|210|420:0.5|0.35|0.2,volume=8,adelay={round((s0+0.18)*1000)}|{round((s0+0.18)*1000)}")
    split = f"[0:a]asplit={1+len(wet)}[m]" + "".join(f"[w{i}]" for i in range(len(wet))) if wet else "[0:a]anull[m]"
    labels = "".join(f"[c{i}]" for i in range(len(parts)))
    graph = ";".join(chains) + ";" + split + ";"
    graph += f"[m]{','.join(wf) if wf else 'anull'}[mm];"
    for i, w in enumerate(wet):
        graph += f"[w{i}]{w}[x{i}];"
    allin = "[mm]" + labels + "".join(f"[x{i}]" for i in range(len(wet)))
    graph += f"{allin}amix=inputs={1+len(parts)+len(wet)}:normalize=0:duration=first,alimiter=limit=0.95[a]"
    script = f"{D}giong/sfx-{number}.txt"
    open(script, "w", encoding="utf-8").write(graph)
    run = subprocess.run([EXE, "-y", "-i", f"{D}giong/video-chuong{number}-nhac.mp4", "-/filter_complex", script, "-map", "0:v", "-map", "[a]",
                          "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", f"{D}giong/video-chuong{number}-sfx2.mp4"],
                         capture_output=True, text=True, errors="replace")
    if run.returncode:
        print(run.stderr[-1800:]); raise SystemExit(1)
    print("xong", number, len(parts) - 1, "tieng,", len(fx), "cau tham", "| khong thay:" if missing else "", missing or "", flush=True)


if __name__ == "__main__":
    for n in [int(x) for x in sys.argv[1:]] or [1, 2, 3, 4]:
        build(n)
