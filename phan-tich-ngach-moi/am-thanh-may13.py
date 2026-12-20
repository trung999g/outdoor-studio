"""Am thanh phu cho phim dai may-so-13 (Ma tiem net): moi tieng dong dat DUNG vao tu dang noi, dung so lan duoc nhac.

Chay (cwd = outdoor-studio): PYTHONIOENCODING=utf-8 PYTHONPATH=. python phan-tich-ngach-moi/am-thanh-lat.py [chuong ...]
Doc stories/may-so-13/giong/video-chuongN-nhac.mp4, ghi video-chuongN-sfx2.mp4 (hinh giu nguyen, nhac nen giu nguyen).
Moc: thoi-gian.json (canh) + chuongN-tu.json (tu nhan dang, giay). Cue gan voi tu da bo dau; ASR nghe sai thi neo bang tu ma ASR da nghe ra (ghi chu ben canh).
Cau thi tham cua suong dung chinh giong doc: bop tieng, vang uot, tre nhe.
Ghi bang cue vao phan-tich-ngach-moi/bang-cue-may13.txt (chuong, canh, giay, loai, tu neo, dinh/rms muc tieu).
"""
import json, math, re, struct, subprocess, sys, unicodedata
import imageio_ffmpeg

EXE = imageio_ffmpeg.get_ffmpeg_exe()
D = "stories/may-so-13/"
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
    # ---- am rieng cua xe giuong nam ----
    if kind == "dong_co":  # diesel u deu, rung nhe
        return (f"aevalsrc='(0.6*sin(2*PI*46*t)+0.4*sin(2*PI*92*t+1.3)+0.25*sin(2*PI*138*t+0.6)+0.1*sin(2*PI*184*t))*(0.75+0.25*sin(2*PI*23*t))':d={d}:s={S},"
                f"lowpass=f=300,afade=t=in:d=1.2,afade=t=out:st={max(d-1.4,0.1):.2f}:d=1.4")
    if kind == "dong_co_cham":  # dong co khong tai o tram dung chan
        return (f"aevalsrc='(0.6*sin(2*PI*38*t)+0.4*sin(2*PI*76*t+0.7)+0.15*sin(2*PI*114*t))*(0.7+0.3*sin(2*PI*13*t))':d={d}:s={S},"
                f"lowpass=f=240,afade=t=in:d=1.0,afade=t=out:st={max(d-1.3,0.1):.2f}:d=1.3")
    if kind == "dong_co_no":  # no may: ron len roi vao nhip
        return (f"aevalsrc='0.8*sin(2*PI*(26+22*t)*t)*(0.55+0.45*sin(2*PI*(10+8*t)*t))*min(1,t*6)*exp(-0.3*t)+0.2*exp(-8*t)*(random(0)-0.5)':d={d}:s={S},"
                f"lowpass=f=420,afade=t=out:st={max(d-0.6,0.1):.2f}:d=0.6")
    if kind == "dong_co_tat":  # tat may: tieng ru thap dan roi im
        return (f"aevalsrc='0.9*sin(2*PI*(48-22*t)*t)*(0.7+0.3*sin(2*PI*(21-9*t)*t))*exp(-1.5*t)':d={d}:s={S},lowpass=f=320,aecho=0.7:0.4:70:0.25")
    if kind == "rung_xe":  # rung nen duong xoc
        return (f"anoisesrc=d={d}:c=brown:a=0.9:r={S},lowpass=f=75,tremolo=f=0.9:d=0.5,afade=t=in:d=1.5,afade=t=out:st={max(d-1.5,0.1):.2f}:d=1.5")
    if kind == "ben_xe":  # ben xe dong nguoi xa
        return (f"anoisesrc=d={d}:c=pink:a=0.6:r={S},bandpass=f=520:w=700,tremolo=f=2.3:d=0.45,afade=t=in:d=1.5,afade=t=out:st={max(d-2,0.1):.2f}:d=2")
    if kind == "dieu_hoa":  # dieu hoa xi nhe
        return (f"anoisesrc=d={d}:c=pink:a=0.6:r={S},bandpass=f=1500:w=1800,lowpass=f=3500,afade=t=in:d={d/3:.2f},afade=t=out:st={2*d/3:.2f}:d={d/3:.2f}")
    if kind == "chuoi_hat":  # chuoi hat go lach cach
        return (f"aevalsrc='exp(-60*mod(t,0.11))*sin(2*PI*1500*t)*lt(mod(t,0.11),0.035)*lt(t,0.5)+0.7*exp(-70*mod(t+0.04,0.17))*sin(2*PI*2100*t)*lt(t,0.62)':d=0.8:s={S},"
                f"bandpass=f=1800:w=2500,aecho=0.7:0.4:30:0.25")
    if kind == "bam_but":  # but bi bam: cach cach
        return f"aevalsrc='exp(-300*mod(t,0.09))*(sin(2*PI*2400*t)+0.5*sin(2*PI*4200*t))*lt(t,0.18)':d=0.25:s={S},highpass=f=1200"
    if kind == "bat_tay":  # bat tay: bop nhe
        return f"aevalsrc='0.8*exp(-30*t)*sin(2*PI*130*t)+0.5*exp(-18*t)*(random(0)-0.5)':d=0.3:s={S},lowpass=f=2500"
    if kind == "rem":  # keo rem
        return (f"anoisesrc=d={d}:c=pink:a=0.6:r={S},bandpass=f=2200:w=2500,volume='pow(sin(PI*t/{d}),1.5)':eval=frame")
    if kind == "bip_ghi":  # bip ghi am
        return f"aevalsrc='sin(2*PI*{1200*v}*t)*lt(t,0.18)':d=0.3:s={S},afade=t=out:st=0.15:d=0.04"
    if kind == "ghi_am":  # tieng ban ghi am phat lai: xi nhe va rung
        return (f"anoisesrc=d={d}:c=pink:a=0.6:r={S},bandpass=f=2200:w=1800,tremolo=f=6.5:d=0.4,afade=t=in:d=0.4,afade=t=out:st={max(d-0.6,0.1):.2f}:d=0.6")
    if kind == "xi_hoi":  # phanh hoi xi
        return f"anoisesrc=d={d}:c=white:a=0.9:r={S},bandpass=f=5000:w=5000,volume='exp(-2.2*t)':eval=frame"
    if kind == "cua_xe":  # cua xe xi hoi mo
        return (f"aevalsrc='exp(-12*t)*sin(2*PI*70*t)+0.4*exp(-4*t)*(random(0)-0.5)*lt(t,0.5)':d=1.0:s={S},lowpass=f=2200,aecho=0.7:0.4:50:0.2")
    if kind == "giat":  # giat so: soat mot cai
        return f"aevalsrc='exp(-40*t)*(random(0)-0.5)+0.5*exp(-30*t)*sin(2*PI*180*t)':d=0.25:s={S},highpass=f=150"
    if kind == "dua_bat":  # dua cham bat
        return f"aevalsrc='exp(-200*mod(t,0.12))*sin(2*PI*2100*t)*lt(t,0.24)':d=0.3:s={S},highpass=f=900,aecho=0.7:0.3:30:0.2"
    if kind == "go_kinh":  # go go mat dong ho
        return f"aevalsrc='exp(-160*mod(t,0.18))*(sin(2*PI*3000*t)+0.6*sin(2*PI*4600*t))*lt(t,0.36)':d=0.4:s={S},highpass=f=1500,aecho=0.7:0.3:20:0.2"
    if kind == "ngan_keo":  # ngan keo kim loai rit
        return (f"anoisesrc=d={d}:c=pink:a=0.6:r={S},bandpass=f=2200:w=1800,tremolo=f=11:d=0.8,afade=t=in:d=0.12,afade=t=out:st={max(d-0.3,0.1):.2f}:d=0.3")
    if kind == "den_ong":  # den ong nhap nhay
        return (f"aevalsrc='(0.4*sin(2*PI*100*t)+0.2*sin(2*PI*300*t))*(0.4+0.6*lt(mod(t,0.53),0.31))+if(lt(random(1),0.0008),(random(0)-0.5)*3,0)':d={d}:s={S},"
                f"highpass=f=70,afade=t=in:d=0.5,afade=t=out:st={max(d-0.8,0.1):.2f}:d=0.8")
    if kind == "chuong_gio":  # chuong gio o am tho
        return (f"aevalsrc='(exp(-4*mod(t,0.85))*sin(2*PI*2349*t)+0.7*exp(-4*mod(t+0.31,1.1))*sin(2*PI*2794*t)+0.5*exp(-5*mod(t+0.6,0.7))*sin(2*PI*3136*t))*min(1,t*50)':d={d}:s={S},"
                f"aecho=0.7:0.4:80:0.3,afade=t=out:st={max(d-0.8,0.1):.2f}:d=0.8")
    if kind == "con_trung":  # con trung dem
        return (f"aevalsrc='sin(2*PI*4300*t)*(0.5+0.5*sin(2*PI*33*t))*(0.5+0.5*sin(2*PI*0.4*t))+0.5*sin(2*PI*5100*t)*(0.5+0.5*sin(2*PI*27*t))*(0.5+0.5*sin(2*PI*0.23*t+1))':d={d}:s={S},"
                f"afade=t=in:d=1.5,afade=t=out:st={max(d-1.5,0.1):.2f}:d=1.5")
    if kind == "lo_dat":  # dat lo ram ram
        return f"anoisesrc=d={d}:c=brown:a=0.9:r={S},lowpass=f=150,volume='exp(-1.5*t)*min(1,t*8)':eval=frame"
    # ---- am rieng cua tiem net ----
    if kind == "quat_may":  # quat may tinh va u dien: nen tiem net
        return (f"anoisesrc=d={d}:c=pink:a=0.5:r={S},bandpass=f=260:w=260,tremolo=f=0.3:d=0.2,"
                f"afade=t=in:d=2,afade=t=out:st={max(d-2,0.1):.2f}:d=2")
    if kind == "go_phim":  # go phim lach cach
        return (f"aevalsrc='exp(-260*mod(t,0.13+0.04*sin(7*t)))*(random(0)-0.5)*1.6':d={d}:s={S},highpass=f=900,lowpass=f=6500,"
                f"afade=t=out:st={max(d-0.2,0.05):.2f}:d=0.2")
    if kind == "ngay":  # tieng ngay
        return (f"anoisesrc=d={d}:c=brown:a=0.9:r={S},lowpass=f=420,volume='pow(sin(PI*mod(t,2.2)/2.2),6)':eval=frame")
    if kind == "xe_may":  # xe may chay
        return (f"aevalsrc='(0.6*sin(2*PI*58*t)+0.4*sin(2*PI*116*t+1)+0.2*sin(2*PI*174*t))*(0.7+0.3*sin(2*PI*29*t))':d={d}:s={S},"
                f"lowpass=f=700,afade=t=in:d=0.8,afade=t=out:st={max(d-1.2,0.1):.2f}:d=1.2")
    if kind == "thang_may":  # thang may u va rung
        return (f"aevalsrc='0.7*sin(2*PI*55*t)*(0.8+0.2*sin(2*PI*3*t))':d={d}:s={S},lowpass=f=300,"
                f"afade=t=in:d=0.4,afade=t=out:st={max(d-0.8,0.1):.2f}:d=0.8")
    if kind == "sam":  # cua dong sam
        return (f"aevalsrc='exp(-11*t)*sin(2*PI*(70-25*t)*t)+0.6*exp(-60*t)*(random(0)-0.5)':d=1.2:s={S},lowpass=f=1600,"
                f"aecho=0.8:0.6:70|160|320:0.5|0.3|0.15")
    if kind == "may_bat":  # may bat: tieng ron len
        return (f"aevalsrc='0.5*sin(2*PI*(180+900*t)*t)*min(1,t*8)*exp(-0.9*t)':d=1.2:s={S},highpass=f=150")
    if kind == "may_tat":  # may tat: ha dan
        return (f"aevalsrc='0.5*sin(2*PI*(900-700*t)*t)*exp(-1.6*t)':d=1.4:s={S},highpass=f=120")
    raise ValueError(kind)


# ---- hieu chuan muc: tieng ngan dua ve dinh -8..-15 dB; nen keo dai ve rms -28..-32 dB (giong trung binh ~-16 dB) ----
TARGET = {  # ("rms"|"peak"|"rmsall", dB)
    "phong": ("rms", -38),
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
TARGET.update({
    "dong_co": ("rms", -30), "dong_co_cham": ("rms", -32), "rung_xe": ("rms", -33), "ben_xe": ("rms", -31), "dieu_hoa": ("rms", -30),
    "ghi_am": ("rms", -29), "den_ong": ("rms", -31), "con_trung": ("rms", -32), "rem": ("peak", -14),
    "dong_co_no": ("peak", -14), "dong_co_tat": ("peak", -13), "lo_dat": ("peak", -13),
    "chuoi_hat": ("peak", -14), "bam_but": ("peak", -13), "bat_tay": ("peak", -14), "bip_ghi": ("peak", -14),
    "xi_hoi": ("peak", -12), "cua_xe": ("peak", -12), "giat": ("peak", -12), "dua_bat": ("peak", -14),
    "go_kinh": ("peak", -14), "ngan_keo": ("peak", -14), "chuong_gio": ("peak", -15),
})
TARGET.update({"quat_may": ("rms", -34), "go_phim": ("rms", -27), "ngay": ("peak", -15), "xe_may": ("rms", -31),
               "thang_may": ("rms", -31), "sam": ("peak", -8), "may_bat": ("peak", -14), "may_tat": ("peak", -14)})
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


# ======== Chuong 1: Ba luat cua tiem net ========
cue(1, 1, "quat_may", "mang", 1, -1.0, 118.0)                       # nen quat may ca chuong
cue(1, 1, "may_bat", "bat", 1, 0.0)                               # may so 13 tu bat
cue(1, 1, "go_phim", "go", 1, 0.0, 2.2)                           # dang go do
cue(1, 2, "den_ong", "tiem", 1, 0.0, 6.0)                         # den ong tiem net
cue(1, 3, "ngay", "ngu", 2, 0.4, 4.4)                             # chu Tu ngu guc
cue(1, 7, "buoc", "vong", 1, 0.0, 0.3, v=0.9, times=4, gap=0.45)  # anh Duy di mot vong
cue(1, 8, "buoc", "xem", 1, 0.0, 0.3, v=0.8, times=3, gap=0.45)   # toi toi xem may 13
cue(1, 8, "dat_do", "day", 2, 0.0, v=0.7)                         # soi day nguon duoi san
cue(1, 9, "giay", "dem", 1, 0.0, 1.0)                             # dem tien trong vi
cue(1, 10, "may_bat", "quay", 1, -0.2)                            # quat may 13 quay vu
cue(1, 10, "tim", "xanh", 1, 0.0, 3.0)                            # man hinh sang xanh
cue(1, 11, "go_phim", "chu", 1, 0.0, 2.6)                         # tung chu nhay len
cue(1, 11, "ting", "phat", 1, -0.3)                               # tin nhan hien
cue(1, 12, "tim", "lanh", 1, 0.0, 3.0)                            # lanh ca nguoi
cue(1, 13, "ngay", "ngay", 1, 0.2, 4.4)                           # ngay tiep
cue(1, 14, "go_phim", "mo", 1, 0.0, 1.4)                          # mo nhat ky ket noi
cue(1, 15, "may_tat", "tat", 1, 0.0)                              # man hinh tu tat
cue(1, 15, "dat_do", "day", 1, 0.2, v=0.6)                        # day cuon so qua quay
# ======== Chuong 2: Cuon so ghi ca ========
cue(2, 1, "quat_may", "cung", 1, -0.2, 52.0)                      # nen tiem net den luc ra cau
cue(2, 1, "lat_trang", "cung", 1, 0.0, times=2, gap=0.9)          # lat cuon so
cue(2, 3, "lat_trang", "dong", 1, 0.0)                            # lat toi dong ghi chu
cue(2, 6, "tho_dai", "na", 1, 0.0, 0.55)                          # Na noi nho
cue(2, 7, "may_bat", "bat", 1, 0.0)                               # may 13 lai bat
cue(2, 7, "ting", "sao", 1, -0.3)                                 # tin nhan hien
cue(2, 9, "xe_may", "chay", 1, -0.2, 9.0)                         # chay xe len doc cau
cue(2, 9, "dong_co", "container", 1, 0.0, 4.0)                    # xe container xa
cue(2, 9, "gio", "gio", 1, 0.0, 30.0)                             # gio song lanh
cue(2, 11, "go_phim", "go", 1, 0.0, 2.0)                          # mot dong chu dang go
cue(2, 12, "rung", "rung", 1, 0.0)                                # dien thoai rung trong tui
cue(2, 12, "ting", "tin", 1, 0.0)                                 # tin nhan tu tai khoan la
cue(2, 13, "tim", "ngon", 1, 0.0, 3.0)                            # ngon tay dung tren man hinh
cue(2, 14, "xe_may", "ve", 1, -0.4, 2.5)                          # ve toi tiem
cue(2, 14, "quat_may", "ve", 1, 0.0, 30.0)                        # nen tiem net lai
cue(2, 14, "go_phim", "go", 1, 0.0, 1.6)                          # ca dem no go phim
cue(2, 15, "lat_trang", "nghien", 1, 0.0)                        # nghieng cuon so
cue(2, 15, "tim", "phat", 1, 0.0, 3.0)                            # Phat. Em ten Phat?
# ======== Chuong 3: Tang muoi ba ========
cue(3, 1, "quat_may", "anh", 1, -0.2, 62.0)                       # nen tiem net
cue(3, 1, "go_phim", "go", 1, 0.0, 3.0)                           # lang le go
cue(3, 5, "may_bat", "bat", 1, 0.0)                               # may 13 bat
cue(3, 5, "go_phim", "go", 1, 0.0, 1.5)                           # tay toi van go
cue(3, 6, "go_phim", "chu", 1, 0.0, 2.2)                          # chu hien len cham
cue(3, 6, "ting", "minh", 1, -0.3)                                # tin nhan khach 13
cue(3, 7, "ting", "vi", 1, -0.3)                                  # tin nhan khach 13
cue(3, 8, "keu_cua", "ghe", 1, 0.0, 0.9)                          # cai ghe lun xuong
cue(3, 8, "tim", "lung", 1, 0.0, 3.0)
cue(3, 9, "giay", "tai", 1, 0.0, 0.7)                              # to giay nhau
cue(3, 10, "xe_may", "tro", 1, -0.2, 9.0)                         # anh Duy cho toi chay doc Nguyen Hue
cue(3, 11, "gio", "cua", 1, 0.0, 8.0)                             # cao oc cu, cua kinh phu bui
cue(3, 12, "cong_tac", "an", 1, 0.0)                              # an nut khong so
cue(3, 12, "thang_may", "rung", 1, -0.1, 3.0)                     # thang may rung len
cue(3, 13, "quat_may", "quat", 1, 0.0, 26.0)                      # quat may tinh vong tu cuoi day
cue(3, 13, "buoc", "truoc", 1, 0.0, 0.3, v=0.85, times=4, gap=0.45)  # anh Duy di truoc
cue(3, 14, "tim", "chao", 1, 0.0, 3.0)                            # Chao Phat
cue(3, 15, "sam", "sam", 1, 0.0)                                  # cua dong sam
cue(3, 15, "cong_tac", "tat", 1, 0.0)                             # den pin vut tat
# ======== Chuong 4: Choi het van ========
cue(4, 1, "may_bat", "sang", 1, 0.0)                              # man hinh sang len
cue(4, 1, "quat_may", "man", 1, -0.2, 70.0)                       # nen phong may tang 13
cue(4, 4, "go_phim", "go", 1, 0.0, 2.2)                           # bong nguoi cui go phim
cue(4, 6, "lat_trang", "mo", 1, 0.0)                              # mo cuon so
cue(4, 7, "keu_cua", "ge", 1, 0.0, 0.9)                          # ghe 12 quay lai
cue(4, 10, "but_may", "net", 1, 0.0, 3.0)                         # net chu run run
cue(4, 11, "may_tat", "cham", 1, 0.0)                             # quat may 13 cham dan roi tat
cue(4, 12, "xe_may", "ghe", 1, -0.3, 4.0)                         # ghe Cau Sai Gon
cue(4, 12, "gio", "cau", 1, 0.0, 8.0)                             # gio song
cue(4, 13, "lat_trang", "mo", 1, 0.0)                             # mo san cuon so
cue(4, 14, "tim", "muc", 1, 0.0, 3.0)                             # muc con uot
cue(4, 15, "may_bat", "bat", 1, 0.0)                              # may 13 vua bat
cue(4, 15, "go_phim", "go", 1, 0.0, 1.8)                          # dong chu dang go do
cue(4, 15, "ting", "phat", 1, -0.3)                               # hen mai nha

# (chuong, canh, tu_dau, nth_dau, tu_cuoi, nth_cuoi, cao_do, am_luong, tre_s): ban vang uot cua chinh giong doc
WHISPER = [  # giong khach 13: nghet nhu qua loa may, vang nhe
    (1, 11, "phat", 1, "doi", 1, 1.0, 0.9, 0.05),
    (2, 7, "sao", 1, "roi", 1, 1.0, 0.9, 0.05),
    (2, 12, "cam", 1, "thoi", 1, 1.0, 0.9, 0.05),
    (3, 6, "minh", 1, "ky", 1, 1.0, 0.9, 0.05),
    (3, 7, "vi", 1, "nam", 1, 1.0, 0.9, 0.05),
    (4, 3, "choi", 1, "13", 1, 1.0, 0.8, 0.05),
    (4, 5, "anh", 1, "tat", 1, 1.0, 0.7, 0.05),     # giong anh Duy vong qua cua kinh
    (4, 15, "phat", 1, "nha", 1, 1.0, 1.0, 0.05),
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
    for ch, sc, first, nf, last, nl, pitch, vol, lag in WHISPER:
        if ch != number:
            continue
        a, b = window(times, sc)
        sp = span(words, a, b, first, nf, last, nl)
        if sp is None:
            missing.append((sc, "WHISPER", first)); continue
        fx.append((sp[0] + COVER, sp[1] + COVER, pitch, vol, lag))
    wf, wet = [], []
    for s0, s1, pitch, vol, lag in fx:
        wet.append(f"atrim={s0-0.02:.2f}:{s1+0.05:.2f},asetpts=PTS-STARTPTS,asetrate=44100*{pitch},aresample=44100,lowpass=f=1100,highpass=f=140,"
                   f"aecho=0.8:0.7:90|210|420:0.5|0.35|0.2,volume={vol},adelay={round((s0+lag)*1000)}|{round((s0+lag)*1000)}")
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
    with open("phan-tich-ngach-moi/bang-cue-may13.txt", "a", encoding="utf-8") as f:
        for ch, sc, at, kind, token, ws, k, n in sorted(table, key=lambda r: r[2]):
            f.write(f"C{ch} canh {sc:>2}  {at:7.2f}s  {kind:<11} neo '{token}' @{ws:.2f}s  lan {k}/{n}  muc tieu {TARGET[kind][0]} {TARGET[kind][1]} dB\n")
        for ms in missing:
            f.write(f"C{number} THIEU NEO {ms}\n")
        for s0, s1, *_ in fx:
            f.write(f"C{number} tieng co ma {s0:.2f}-{s1:.2f}s\n")
    print("xong", number, len(parts) - 1, "tieng,", len(fx), "cau tham", "| khong thay:" if missing else "", missing or "", flush=True)
    return len(parts) - 1, len(fx), missing


if __name__ == "__main__":
    args = [int(x) for x in sys.argv[1:]] or [1, 2, 3, 4]
    if len(args) == 4:
        open("phan-tich-ngach-moi/bang-cue-may13.txt", "w", encoding="utf-8").close()
    tot = 0
    for n in args:
        r = build(n)
        tot += r[0]
    print("TONG", tot, "tieng")
