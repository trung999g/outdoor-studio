"""Am thanh phu cho phim dai da-lat-so-khach (Homestay Da Lat co cuon so khach): moi tieng dong trong loi ke duoc dat DUNG vao tu dang noi, dung so lan duoc nhac.

Chay (cwd = outdoor-studio): PYTHONIOENCODING=utf-8 PYTHONPATH=. python phan-tich-ngach-moi/am-thanh-lat.py [chuong ...]
Doc stories/da-lat-so-khach/giong/video-chuongN-nhac.mp4, ghi video-chuongN-sfx2.mp4 (hinh giu nguyen, nhac nen giu nguyen).
Moc: thoi-gian.json (canh) + chuongN-tu.json (tu nhan dang, giay). Cue gan voi tu da bo dau; ASR nghe sai thi neo bang tu ma ASR da nghe ra (ghi chu ben canh).
Cau thi tham cua suong dung chinh giong doc: bop tieng, vang uot, tre nhe.
Ghi bang cue vao phan-tich-ngach-moi/bang-cue-lat.txt (chuong, canh, giay, loai, tu neo, dinh/rms muc tieu).
"""
import json, math, re, struct, subprocess, sys, unicodedata
import imageio_ffmpeg

EXE = imageio_ffmpeg.get_ffmpeg_exe()
D = "stories/da-lat-so-khach/"
COVER = 2.5
S = 44100


def plain(word):
    word = unicodedata.normalize("NFD", word.lower().replace("đ", "d"))
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in word if unicodedata.category(c) != "Mn"))


def sources(kind, d=1.0, v=1.0):
    if kind == "phong":  # nen suong va gio: rat thap
        return (f"anoisesrc=d={d}:c=brown:a=0.5:r={S},lowpass=f=240,afade=t=in:d=1.5,afade=t=out:st={d-1.5:.2f}:d=1.5")
    if kind == "gio":  # suong/gio keo dai
        return (f"anoisesrc=d={d}:c=pink:a=0.6:r={S},bandpass=f=650:w=450,tremolo=f=0.4:d=0.7,"
                f"afade=t=in:d={d/3:.2f},afade=t=out:st={2*d/3:.2f}:d={d/3:.2f}")
    if kind == "suong_tham":  # hoi tho cua suong: nghe len
        return (f"anoisesrc=d={d}:c=pink:a=0.6:r={S},bandpass=f=2800:w=2000,tremolo=f=3.6:d=0.85,"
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
    if kind == "go":  # mot nhat go cua go
        return (f"aevalsrc='exp(-34*t)*(0.95*sin(2*PI*({90*v}-60*t)*t)+0.45*sin(2*PI*205*t)*exp(-22*t)+0.25*sin(2*PI*337*t)*exp(-38*t))"
                f"+0.5*exp(-420*t)*(random(0)-0.5)':d=0.6:s={S},aecho=0.8:0.55:23|47|95|180:0.45|0.3|0.2|0.12")
    if kind == "chia_khoa":  # chum chia khoa lanh canh
        return (f"aevalsrc='(exp(-30*mod(t,0.13))*(sin(2*PI*3300*t)+0.5*sin(2*PI*5100*t)))*lt(t,0.55)':d=0.7:s={S},highpass=f=1800,aecho=0.7:0.4:35:0.3")
    if kind == "chen":  # coc/chen su cham mat go
        return (f"aevalsrc='exp(-52*t)*(sin(2*PI*2700*t)+0.6*sin(2*PI*4100*t))+0.35*exp(-300*t)*(random(0)-0.5)':d=0.5:s={S},"
                f"aecho=0.7:0.4:35|90:0.3|0.15")
    if kind == "dong_cua":  # dong cua/dong so: thup nhe
        return (f"aevalsrc='exp(-16*t)*sin(2*PI*95*t)+0.5*exp(-300*t)*(random(0)-0.5)':d=0.5:s={S},lowpass=f=1400,aecho=0.7:0.4:50:0.25")
    if kind == "khoa":  # chot/khoa: cach cach
        return (f"aevalsrc='exp(-90*mod(t,0.22))*(sin(2*PI*2000*t)+0.4*sin(2*PI*3400*t))*lt(t,0.44)':d=0.6:s={S},highpass=f=900,aecho=0.7:0.3:25:0.2")
    if kind == "ting":  # tin nhan
        return f"aevalsrc='exp(-8*t)*(sin(2*PI*1568*t)+0.5*sin(2*PI*2349*t))':d=0.9:s={S},aecho=0.7:0.4:80:0.25"
    if kind == "rung":  # dien thoai rung
        return f"aevalsrc='0.6*sin(2*PI*170*t)*lt(mod(t,0.45),0.25)*lt(t,1.3)':d=1.4:s={S},lowpass=f=600,aecho=0.6:0.3:30:0.2"
    if kind == "dong_ho":  # tich tac
        return (f"aevalsrc='exp(-220*mod(t,1))*(random(0)-0.5)+0.6*exp(-220*mod(t+0.5,1))*(random(1)-0.5)':d={d}:s={S},"
                f"highpass=f=1500,lowpass=f=5000")
    if kind == "lau":  # lau ban
        return (f"anoisesrc=d={d}:c=pink:a=0.6:r={S},bandpass=f=1300:w=900,tremolo=f=3.2:d=0.8,"
                f"afade=t=in:d=0.3,afade=t=out:st={d-0.4:.2f}:d=0.4")
    if kind == "run_dua":  # ly run trong tay
        return f"aevalsrc='exp(-70*mod(t,0.07))*sin(2*PI*2900*t)*lt(t,{d})':d={d}:s={S},highpass=f=1500,afade=t=out:st={max(d-0.3,0.1):.2f}:d=0.3"
    if kind == "khoc":  # khoc khe
        return (f"anoisesrc=d={d}:c=pink:a=0.5:r={S},bandpass=f=1400:w=1100,tremolo=f=4.5:d=0.9,"
                f"afade=t=in:d={d/3:.2f},afade=t=out:st={2*d/3:.2f}:d={d/3:.2f}")
    if kind == "giay":  # giay sot soat
        return (f"anoisesrc=d={d}:c=white:a=0.5:r={S},bandpass=f=4300:w=3000,tremolo=f=22:d=0.7,"
                f"afade=t=in:d=0.15,afade=t=out:st={d-0.3:.2f}:d=0.3")
    if kind == "tho_dai":  # tieng tho dai: vao nhanh, xep dan
        return (f"anoisesrc=d={d}:c=pink:a=0.9:r={S},bandpass=f=1000:w=1500,volume='min(t/0.3,1)*exp(-1.3*max(t-0.3,0))':eval=frame")
    if kind == "cuoi":  # cuoi khe
        return (f"anoisesrc=d={d}:c=pink:a=0.9:r={S},bandpass=f=900:w=1400,volume='lt(mod(t,0.24),0.13)*sin(PI*mod(t,0.24)/0.13)':eval=frame")
    if kind == "sut":  # sut sit
        return (f"anoisesrc=d={d}:c=white:a=0.9:r={S},bandpass=f=2600:w=2200,volume='lt(mod(t,0.35),0.12)*sin(PI*mod(t,0.35)/0.12)':eval=frame")
    if kind == "nghen":  # nghen: vai nhip giam dan
        return (f"anoisesrc=d={d}:c=pink:a=0.9:r={S},bandpass=f=700:w=900,volume='lt(mod(t,0.45),0.16)*sin(PI*mod(t,0.45)/0.16)*exp(-1.4*t)':eval=frame")
    # ---- am rieng cua Da Lat ----
    if kind == "xe":  # xe khach dem chay
        return (f"anoisesrc=d={d}:c=brown:a=0.9:r={S},lowpass=f=170,tremolo=f=11:d=0.35,afade=t=in:d=0.8,afade=t=out:st={d-1.2:.2f}:d=1.2")
    if kind == "chuong_cua":  # chuong nho o cong
        return (f"aevalsrc='exp(-5*t)*(sin(2*PI*2093*t)+0.6*sin(2*PI*3136*t)+0.35*sin(2*PI*4186*t))*min(1,t*200)':d=1.4:s={S},aecho=0.7:0.4:60:0.25")
    if kind == "chuong_dh":  # chuong dong ho: mot tieng
        return (f"aevalsrc='exp(-2.2*t)*(sin(2*PI*392*t)+0.5*sin(2*PI*784*t)+0.3*sin(2*PI*1180*t))*min(1,t*300)':d=2.0:s={S},aecho=0.8:0.5:90|220:0.4|0.25")
    if kind == "lo_suoi":  # lo suoi/bep cui no lep bep
        return (f"aevalsrc='if(lt(random(1),0.0004),(random(0)-0.5)*4*random(3),0)+0.02*(random(2)-0.5)':d={d}:s={S},"
                f"bandpass=f=1800:w=3000,afade=t=in:d=0.8,afade=t=out:st={d-1.2:.2f}:d=1.2")
    if kind == "lo_tat":  # lua nhat dan
        return (f"aevalsrc='if(lt(random(1),0.0004),(random(0)-0.5)*4*random(3),0)+0.02*(random(2)-0.5)':d={d}:s={S},"
                f"bandpass=f=1800:w=3000,afade=t=in:d=0.5,afade=t=out:st={d*0.2:.2f}:d={d*0.8:.2f}")
    if kind == "den_long":  # den long/den hien lac nhe, day treo ket
        return (f"anoisesrc=d={d}:c=pink:a=0.6:r={S},bandpass=f=420:w=250,tremolo=f=2.2:d=0.95,afade=t=in:d={d/3:.2f},afade=t=out:st={2*d/3:.2f}:d={d/3:.2f}")
    if kind == "but_may":  # but may sot soat tren giay
        return (f"anoisesrc=d={d}:c=white:a=0.6:r={S},bandpass=f=3800:w=3000,tremolo=f=7:d=1.0,afade=t=in:d=0.1,afade=t=out:st={max(d-0.25,0.1):.2f}:d=0.25")
    if kind == "lat_trang":  # lat trang so
        return (f"anoisesrc=d=0.5:c=white:a=0.9:r={S},bandpass=f=3200:w=3000,volume='pow(sin(PI*t/0.5),2)':eval=frame")
    if kind == "nuoc_rot":  # rot nuoc/tra
        return (f"anoisesrc=d={d}:c=pink:a=0.6:r={S},bandpass=f=1800:w=1600,tremolo=f=13:d=0.5,afade=t=in:d=0.2,afade=t=out:st={max(d-0.4,0.1):.2f}:d=0.4")
    if kind == "nuoc_xoay":  # nuoc chay xoay vao cong
        return (f"anoisesrc=d={d}:c=pink:a=0.7:r={S},bandpass=f=700:w=500,tremolo=f=5:d=0.8,afade=t=in:d=0.5,afade=t=out:st={d-1.0:.2f}:d=1.0")
    if kind == "am":  # hoi nuoc/am dong
        return (f"anoisesrc=d={d}:c=white:a=0.5:r={S},bandpass=f=4200:w=3500,tremolo=f=0.8:d=0.3,afade=t=in:d=0.5,afade=t=out:st={d-0.9:.2f}:d=0.9")
    if kind == "dat_do":  # dat vat nho len ban
        return (f"aevalsrc='exp(-45*t)*(sin(2*PI*({160*v}-60*t)*t)+0.5*sin(2*PI*410*t))+0.4*exp(-350*t)*(random(0)-0.5)':d=0.35:s={S},lowpass=f=1800,aecho=0.7:0.4:40:0.2")
    if kind == "bip":  # may quay bip bip
        return f"aevalsrc='sin(2*PI*1000*t)*lt(mod(t,0.3),0.12)':d=0.55:s={S},afade=t=out:st=0.45:d=0.1"
    if kind == "cong_tac":  # bat/tat cong tac den
        return f"aevalsrc='exp(-200*t)*(sin(2*PI*1300*t)+0.5*sin(2*PI*2900*t))+0.4*exp(-700*t)*(random(0)-0.5)':d=0.15:s={S},highpass=f=500"
    if kind == "chim":  # chim hot khi sang
        return (f"aevalsrc='lt(mod(t,0.9),0.12)*sin(2*PI*(3400+2200*mod(t,0.9)/0.12)*t)*sin(PI*mod(t,0.9)/0.12)':d=2.7:s={S},aecho=0.6:0.3:80:0.25")
    if kind == "giot":  # giot nuoc
        return f"aevalsrc='exp(-35*t)*sin(2*PI*(1100+900*t)*t)':d=0.3:s={S},aecho=0.6:0.3:60:0.25"
    if kind == "keo_cat":  # keo cat canh: hai nhat
        return (f"aevalsrc='exp(-70*mod(t,0.17))*(sin(2*PI*3100*t)+0.6*sin(2*PI*6300*t))*lt(t,0.34)+0.3*exp(-500*mod(t,0.17))*(random(0)-0.5)':d=0.5:s={S},"
                f"highpass=f=1500,aecho=0.7:0.3:30:0.2")
    if kind == "cua_chup":  # man trap may anh
        return (f"aevalsrc='exp(-250*mod(t,0.12))*(random(0)-0.5)*lt(t,0.24)':d=0.4:s={S},highpass=f=800,lowpass=f=6000,volume=3")
    raise ValueError(kind)


# ---- hieu chuan muc: tieng ngan dua ve dinh -8..-15 dB; nen keo dai ve rms -28..-32 dB (giong trung binh ~-16 dB) ----
TARGET = {  # ("rms"|"peak"|"rmsall", dB)
    "phong": ("rms", -40),
    "gio": ("rms", -30), "suong_tham": ("rms", -29), "tim": ("rms", -29), "xe": ("rms", -30), "den_long": ("rms", -30),
    "but_may": ("rms", -29), "nuoc_rot": ("rms", -29), "nuoc_xoay": ("rms", -29), "am": ("rms", -30), "khoc": ("rms", -29),
    "lau": ("rms", -30), "giay": ("rms", -29), "rung": ("rms", -28), "keu_cua": ("rms", -28),
    "lo_suoi": ("rmsall", -30), "lo_tat": ("rmsall", -30),
    "go": ("peak", -8), "buoc": ("peak", -13), "chia_khoa": ("peak", -14), "chen": ("peak", -13), "dong_cua": ("peak", -12),
    "khoa": ("peak", -14), "ting": ("peak", -14), "dong_ho": ("peak", -15), "run_dua": ("peak", -14),
    "tho_dai": ("peak", -13), "cuoi": ("peak", -15), "sut": ("peak", -15), "nghen": ("peak", -15),
    "chuong_cua": ("peak", -12), "chuong_dh": ("peak", -11), "lat_trang": ("peak", -13), "dat_do": ("peak", -12),
    "bip": ("peak", -14), "cong_tac": ("peak", -13), "chim": ("peak", -15), "giot": ("peak", -14), "keo_cat": ("peak", -13),
    "cua_chup": ("peak", -13),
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
    elif mode == "rmsall":
        cur = 20 * math.log10(math.sqrt(sum((x / 32768) ** 2 for x in xs) / max(1, len(xs))) or 1e-6)
    else:
        active = [x / 32768 for x in xs if abs(x) / 32768 > 0.05 * peak]
        cur = 20 * math.log10(math.sqrt(sum(a * a for a in active) / max(1, len(active))) or 1e-6)
    _CACHE[key] = target - cur
    return _CACHE[key]


# (chuong, canh, loai, tu_neo, lan_thu, lech, thoi_luong, he_so, so_lan, khoang_cach, roi_dB_moi_lan)
C = []


def cue(ch, sc, kind, token, nth=1, off=0.0, d=0.5, v=1.0, times=1, gap=0.6, fall=0.0):
    C.append((ch, sc, kind, token, nth, off, d, v, times, gap, fall))


# ======== Chuong 1: Ba dieu cua nha ========
cue(1, 1, "xe", "xe", 1, 0.0, 3.5)                                   # "chuyen xe dem"
cue(1, 1, "tho_dai", "nay", 1, 0.25, 0.9)                            # tho dai sau "ba nam nay" (quang nghi)
cue(1, 2, "den_long", "den", 1, 0.0, 3.5)                            # den hien vang nhoe
cue(1, 2, "gio", "suong", 1, -0.3, 5.0)                              # trong suong
cue(1, 2, "chuong_cua", "cong", 1, 0.0)                              # ba chu dung o cong
cue(1, 3, "but_may", "viet", 1, 0.1, 1.0)                            # "dung viet ten ai"
cue(1, 3, "lat_trang", "khach", 1, 0.3)                              # "so khach"
cue(1, 4, "buoc", "sach", 1, 0.2, 0.3, times=3, gap=0.45)            # chu Tinh xach vali di
cue(1, 4, "dong_cua", "dong", 1, 0.1)                                # "dong cua so"
cue(1, 4, "suong_tham", "suong", 2, 0.0, 1.4)                        # "suong o day hay nghe len" (cau thi tham ben duoi)
cue(1, 5, "dat_do", "dat", 1, 0.0)                                   # dat may anh len ban
cue(1, 5, "keu_cua", "mo", 1, 0.0, 1.0)                              # mo cua so ra mot khe
cue(1, 5, "gio", "hoi", 1, 0.0, 3.5)                                 # hoi lanh tran vao
cue(1, 6, "but_may", "viet", 1, 0.0, 1.4)                            # viet ten vao so
cue(1, 6, "lat_trang", "lat", 1, 0.0, times=3, gap=0.35)             # lat nguoc may trang
cue(1, 6, "tim", "dung", 1, 0.0, 3.0)                                # ngon tay dung lai
cue(1, 7, "suong_tham", "ha", 1, 0.0, 1.5)                           # ten Ha trong so
cue(1, 8, "tim", "thu", 2, 0.0, 3.0)                                 # "Thu." (ten thu hai)
cue(1, 9, "lau", "lau", 1, 0.0, 1.4)                                 # lau bui
cue(1, 9, "lo_suoi", "lo", 1, -0.2, 7.0)                             # lo suoi
cue(1, 10, "cuoi", "cuoi", 1, 0.05, 0.8)                             # cuoi toe
cue(1, 10, "nuoc_rot", "rot", 1, 0.0, 1.6)                           # rot nuoc nong
cue(1, 10, "chen", "nong", 1, 0.55)                                  # dat coc xuong
cue(1, 11, "tho_dai", "nua", 1, 0.3, 0.8)                            # tho dai sau "khong ai gap no nua"
cue(1, 12, "buoc", "cuoi", 1, 0.0, 0.3, times=6, gap=0.5)            # buoc cuoi hanh lang
cue(1, 12, "chen", "cham", 1, 0.0)                                   # tay nam dong nhu co nguoi vua cham
cue(1, 13, "cong_tac", "bat", 1, 0.0)                                # den bat
cue(1, 13, "den_long", "bat", 1, 0.1, 4.5)                           # den sang trong phong bay
cue(1, 14, "tim", "nam", 1, 0.3, 3.5)                                # nam khong ngu
cue(1, 14, "dong_ho", "dong", 1, 0.0, 5.0)                           # dong ho 2h50
cue(1, 14, "gio", "dua", 1, 0.0, 3.0)                                # suong dua sat cua so
cue(1, 15, "chuong_dh", "dung", 1, -0.5, v=1.0, times=3, gap=0.75)   # dung ba gio: ba tieng chuong
cue(1, 15, "go", "nhe", 1, 0.5, 0.6, v=0.9)                          # tieng go nhe (quang nghi)
cue(1, 15, "chen", "khay", 1, 0.0)                                   # khay tra
cue(1, 15, "am", "nong", 1, 0.0, 2.5)                                # hoi nong cua tra
cue(1, 15, "giay", "giay", 1, 0.0, 1.0)                              # manh giay
cue(1, 15, "suong_tham", "chi", 1, 0.0, 2.2)                         # "Chi uong di" (cau thi tham)
# ======== Chuong 2: Tieng goi trong suong ========
cue(2, 1, "buoc", "buoc", 1, 0.0, 0.3, times=3, gap=0.4)            # buoc vao nha tam
cue(2, 1, "run_dua", "dun", 1, 0.0, 1.4)                             # tay run (ASR: run -> dun)
cue(2, 1, "nuoc_rot", "do", 1, 0.0, 2.0)                             # do tra vao bon
cue(2, 1, "nuoc_xoay", "chay", 1, 0.0, 2.4)                          # nuoc chay thanh vong xoay
cue(2, 2, "chuong_dh", "phut", 1, 0.35, times=3, gap=0.9)            # ba gio nam phut
cue(2, 2, "gio", "khoang", 1, 0.0, 6.5)                              # khoang trang dac
cue(2, 2, "tim", "than", 1, 0.0, 3.0)                                # nhung nguoi dang cho
cue(2, 3, "suong_tham", "chi", 1, 0.0, 3.4)                          # tieng Ha goi trong suong
cue(2, 4, "tim", "ngoai", 1, 0.0, 4.5)                               # ngoai san co nguoi goi ten chi
cue(2, 4, "suong_tham", "giong", 1, 0.0, 1.5)                        # giong giong het chi
cue(2, 5, "buoc", "chay", 1, 0.0, 0.3, v=1.1, times=6, gap=0.28)     # chay toi cua so
cue(2, 5, "den_long", "den", 1, 0.0, 3.0)                            # den hien con la dom vang mo
cue(2, 5, "tim", "bong", 1, 0.0, 2.5)                                # bong nguoi dung quay lung
cue(2, 6, "khoa", "chot", 1, 0.0)                                    # chot cua so
cue(2, 7, "suong_tham", "xua", 1, 0.0, 1.8)                          # suong muon tieng (ASR: xua nguon)
cue(2, 8, "gio", "xuyen", 1, 0.0, 2.2)                               # tieng het xuyen ke cua
cue(2, 8, "tho_dai", "yen", 1, 0.25, 0.6)                            # tho gap sau khi suong dung yen
cue(2, 9, "gio", "no", 1, 0.0, 5.0)                                  # suong lan qua khe cua
cue(2, 9, "cong_tac", "luot", 1, 0.1, times=3, gap=0.4)              # den tat dan
cue(2, 10, "dong_cua", "dong", 1, 0.0)                               # dong cua lai
cue(2, 11, "dat_do", "dat", 1, 0.1, v=0.8)                           # dat am dong
cue(2, 11, "lo_suoi", "cui", 1, 0.0, 14.0)                           # bep cui
cue(2, 11, "am", "am", 1, 0.0, 3.0)                                  # am dong
cue(2, 12, "tho_dai", "ve", 1, 0.3, 1.2)                             # "no khong ve" (quang nghi)
cue(2, 13, "suong_tham", "lay", 1, 0.0, 2.0)                         # suong lay mot nguoi
cue(2, 13, "tim", "chua", 1, 0.0, 3.0)                               # van chua du
cue(2, 14, "chim", "tan", 1, 0.0)                                    # sang: suong tan, chim hot
cue(2, 14, "buoc", "di", 1, 0.0, 0.3, v=0.8, times=5, gap=0.38)      # hang vet chan uot
cue(2, 15, "chen", "quoc", 1, 0.0)                                   # chiec cuc ao (ASR: quoc)
cue(2, 15, "lat_trang", "mo", 1, 0.2)                                # mo so khach
cue(2, 15, "but_may", "dong", 1, 0.0, 1.5)                           # dong moi hien ra
cue(2, 15, "tim", "thu", 2, 0.0, 3.0)                                # "Thu. Con hai dem."
# ======== Chuong 3: Phong bay ========
cue(3, 1, "buoc", "co", 1, 0.0, 0.3, times=3, gap=0.45)             # dung truoc ba Lanh
cue(3, 1, "chen", "ban", 1, 0.0)                                     # chiec cuc do tren mat ban
cue(3, 2, "lo_suoi", "ba", 1, 0.0, 10.0)                             # lo suoi ben ba Lanh
cue(3, 3, "tho_dai", "mat", 1, 0.45, 0.9)                            # ba Lanh tho dai (quang nghi)
cue(3, 4, "chia_khoa", "chieu", 1, 0.1, 0.7)                         # chia khoa dong (ASR: chieu)
cue(3, 4, "suong_tham", "lanh", 1, 0.0, 1.2)                         # lanh buot
cue(3, 5, "khoa", "canh", 1, 0.3)                                    # tay nam xoay: cua mo KHONG keu ket
cue(3, 5, "gio", "mo", 1, 0.0, 1.5)                                  # hoi lanh tu phong ra
cue(3, 5, "sut", "hoa", 1, 0.0, 0.7)                                 # hit mui hoa nhai
cue(3, 6, "giay", "bang", 1, 0.1, 0.8)                               # bang giay ghi ten
cue(3, 6, "am", "boc", 1, 0.0, 5.0)                                  # ly nao cung boc hoi
cue(3, 7, "giay", "doc", 1, 0.0, 1.2)                                # doc tung manh giay
cue(3, 7, "tim", "ha", 1, 0.0, 3.0)                                  # ly co ten Ha
cue(3, 8, "lat_trang", "trang", 1, 0.1)                              # trang cuoi cua so tay
cue(3, 8, "but_may", "but", 1, 0.0, 1.6)                             # net but nguech ngoac
cue(3, 9, "suong_tham", "suong", 1, -0.3, 1.6)                       # noi chuyen trong suong
cue(3, 9, "tim", "danh", 1, 0.0, 2.5)                                # danh sach
cue(3, 10, "bip", "camera", 1, 0.3)                                  # may quay bip bip
cue(3, 10, "suong_tham", "suong", 1, 0.0, 1.5)                       # khong phai suong dau
cue(3, 11, "but_may", "ky", 1, 0.0, 1.4)                             # ky vao so
cue(3, 11, "suong_tham", "xuong", 1, 0.0, 2.0)                       # suong doi mot cai ten (ASR: xuong = suong)
cue(3, 12, "but_may", "viet", 2, 0.0, 1.8)                           # cuon so tu viet
cue(3, 12, "tho_dai", "di", 1, 0.3, 0.8)                             # roi di
cue(3, 13, "sut", "ba", 1, 0.45, 0.7)                                # sut sit giua hai nguoi (quang nghi)
cue(3, 15, "dong_cua", "dong", 1, 0.1)                               # dong so lai
cue(3, 15, "gio", "xuong", 1, 0.0, 6.0)                              # suong dua vao kinh (ASR: xuong = suong)
cue(3, 15, "suong_tham", "kinh", 1, 0.0, 2.5)                        # dua vao kinh
cue(3, 15, "chuong_cua", "khach", 1, 0.1)                            # vi khach den som
# ======== Chuong 4: Lanh tra gia ========
cue(4, 1, "gio", "dien", 1, 0.0, 8.0)                                # dem cuoi cung (ASR: dien = dem)
cue(4, 1, "tho_dai", "ngu", 1, 0.3, 1.1)                             # khong ai ngu (quang nghi)
cue(4, 1, "lo_tat", "nhom", 1, 0.0, 6.0)                             # lua nhat dan
cue(4, 2, "chen", "ly", 1, 0.3)                                      # cam ly tra
cue(4, 2, "tim", "dinh", 1, 0.0, 4.0)                                # dinh uong
cue(4, 2, "tho_dai", "duoc", 1, 0.2, 0.6)                            # khong bo duoc
cue(4, 3, "dat_do", "cam", 1, 0.0, v=1.4)                            # cam cay but
cue(4, 3, "buoc", "buoc", 1, 0.0, 0.3, times=3, gap=0.55)            # buoc ra khoi hien
cue(4, 4, "sut", "loi", 1, 0.35, 0.7)                                # sut sit sau "xin loi"
cue(4, 4, "nghen", "nghen", 1, 0.35, 1.0)                            # giong nghen
cue(4, 5, "tho_dai", "roi", 1, 0.2, 0.7)                             # tho dai sau "bon muoi nam roi"
cue(4, 5, "suong_tham", "xuong", 1, 0.0, 2.0)                        # suong quen mui (ASR: xuong = suong)
cue(4, 6, "chuong_dh", "gio", 1, 0.3, times=3, gap=0.95)             # ba gio: ba tieng chuong
cue(4, 6, "gio", "xuong", 1, 0.0, 6.5)                               # suong xuong nhu tam chan
cue(4, 6, "buoc", "cac", 1, 0.0, 0.3, v=0.8, times=3, gap=0.45)      # cach hien dung ba buoc chan
cue(4, 7, "suong_tham", "chi", 1, 0.0, 3.6)                          # Ha goi
cue(4, 8, "buoc", "buoc", 1, 0.0, 0.3, times=4, gap=0.5)             # ba buoc ra khoi hien
cue(4, 8, "gio", "giua", 1, 0.0, 3.0)                                # giua khoang trang
cue(4, 9, "gio", "cuon", 1, 0.0, 3.0)                                # suong cuon lai quanh ba
cue(4, 9, "buoc", "keo", 1, 0.0, 0.3, v=1.1, times=3, gap=0.35)      # keo Thu va Minh lui
cue(4, 9, "buoc", "buoc", 1, 0.0, 0.3, v=0.8, times=5, gap=0.45, fall=4.0)  # tieng chan ba nho dan
cue(4, 10, "lat_trang", "lat", 1, 0.0, times=4, gap=0.3)             # so tu lat trang
cue(4, 10, "but_may", "rach", 1, 0.0, 1.2)                           # ngoi but rach ngang
cue(4, 10, "nuoc_rot", "tuon", 1, 0.0, 1.6)                          # muc tuon ra
cue(4, 10, "tim", "mau", 1, 0.0, 1.6)                                # chay mau
cue(4, 11, "giay", "keo", 1, 0.0, 1.0)                               # tam man keo len
cue(4, 11, "giot", "uot", 1, 0.0, times=3, gap=0.45)                 # uot sung: giot nuoc
cue(4, 12, "buoc", "chay", 1, 0.0, 0.3, v=1.1, times=5, gap=0.25)    # Thu chay xuong om em
cue(4, 12, "khoc", "nao", 1, 0.3, 2.0)                               # khong noi duoc loi nao
cue(4, 13, "chim", "sang", 1, 0.0)                                   # sang ra
cue(4, 13, "am", "boc", 1, 0.0, 3.0)                                 # ly tra boc hoi
cue(4, 13, "cuoi", "cuoi", 1, 0.5, 0.8)                              # nu cuoi (quang nghi)
cue(4, 14, "xe", "xe", 1, 0.0, 3.0)                                  # chuyen xe som
cue(4, 14, "chuong_cua", "cong", 1, 0.0)                             # cong
cue(4, 14, "keo_cat", "cat", 1, 0.0)                                 # keo cat canh
cue(4, 14, "tho_dai", "nha", 1, 0.3, 0.7)                            # ong o lai trong nha
cue(4, 15, "cua_chup", "chup", 1, 0.15)                              # anh chup luc rang sang
cue(4, 15, "tim", "bong", 1, 0.0, 3.0)                               # bong nguoi ao len sam
cue(4, 15, "suong_tham", "nhin", 1, 0.0, 2.0)                        # dang nhin xuong
cue(4, 16, "rung", "dung", 1, 0.0, 1.4)                              # dien thoai rung (ASR: rung -> dung)
cue(4, 16, "ting", "tin", 1, 0.0)                                    # tin nhan
cue(4, 16, "lat_trang", "so", 1, 0.0)                                # so khach co them ten
cue(4, 16, "but_may", "net", 1, 0.0, 1.8)                            # net chu rat nhe
cue(4, 16, "suong_tham", "rat", 2, 0.0, 0.8)                         # rat quen

# cau thi tham cua suong dung chinh giong doc: (chuong, canh, tu_dau, nth_dau, tu_cuoi, nth_cuoi)
WHISPER = [
    (1, 4, "suong", 2, "len", 1),     # "Suong o day hay nghe len"
    (1, 15, "chi", 1, "day", 1),      # manh giay cua Ha: "Chi uong di, nong day"
    (2, 3, "chi", 1, "em", 1),        # "Chi Thu oi... chi ra day voi em"
    (3, 14, "ten", 1, "thay", 1),     # "Ten chi gach duoc bang ten cua nguoi tu nguyen o lai thay"
    (4, 7, "chi", 1, "qua", 1),       # "Chi Thu oi... em lanh qua"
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


def span(words, a, b, first, nth_first, last, nth_last):
    wf = find(words, a, b, first, nth_first)
    if wf is None:
        return None
    hits = [w for w in words if wf["s"] <= w["s"] < b + 0.5 and plain(w["w"]) == last]
    if len(hits) < nth_last:
        return None
    return wf["s"], hits[nth_last - 1]["e"]


def build(number):
    times = json.load(open(D + "thoi-gian.json", encoding="utf-8"))[number - 1]
    words = json.load(open(f"{D}giong/chuong{number}-tu.json", encoding="utf-8"))
    parts, missing, table = [], [], []
    length = times["tong"] + COVER
    parts.append((0.0, "phong", length, 1.0, 0.0))
    for ch, sc, kind, token, nth, off, d, v, times_n, gap, fall in C:
        if ch != number:
            continue
        a, b = window(times, sc)
        w = find(words, a, b, token, nth)
        if w is None:
            missing.append((sc, token, nth))
            continue
        for i in range(times_n):
            at = COVER + w["s"] + off + i * gap
            parts.append((at, kind, d, v * (1 + 0.05 * ((i % 2) - 0.5)), -fall * i))
            table.append((number, sc, at, kind, token, w["s"] + COVER, i + 1, times_n))
    chains = []
    for i, (at, kind, d, v, extra) in enumerate(parts):
        ms = round(at * 1000)
        chains.append(f"{sources(kind, d, v)},volume={gain(kind, d, v) + extra:.1f}dB,adelay={ms}|{ms}[c{i}]")
    fx = []
    for ch, sc, first, nf, last, nl in WHISPER:
        if ch != number:
            continue
        a, b = window(times, sc)
        sp = span(words, a, b, first, nf, last, nl)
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
    with open("phan-tich-ngach-moi/bang-cue-lat.txt", "a", encoding="utf-8") as f:
        for ch, sc, at, kind, token, ws, k, n in sorted(table, key=lambda r: r[2]):
            f.write(f"C{ch} canh {sc:>2}  {at:7.2f}s  {kind:<11} neo '{token}' @{ws:.2f}s  lan {k}/{n}  muc tieu {TARGET[kind][0]} {TARGET[kind][1]} dB\n")
        for ms in missing:
            f.write(f"C{number} THIEU NEO {ms}\n")
        for s0, s1 in fx:
            f.write(f"C{number} cau thi tham {s0:.2f}-{s1:.2f}s\n")
    print("xong", number, len(parts) - 1, "tieng,", len(fx), "cau tham", "| khong thay:" if missing else "", missing or "", flush=True)
    return len(parts) - 1, len(fx), missing


if __name__ == "__main__":
    args = [int(x) for x in sys.argv[1:]] or [1, 2, 3, 4]
    if len(args) == 4:
        open("phan-tich-ngach-moi/bang-cue-lat.txt", "w", encoding="utf-8").close()
    tot = 0
    for n in args:
        r = build(n)
        tot += r[0]
    print("TONG", tot, "tieng")
