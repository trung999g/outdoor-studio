"""Hook 5,9 giây cho phim Máy số 13 (may-so-13), kiểu 6 + 2: đồng hồ 3:13 kêu bíp ba nhát khô, khung chat tự gõ từng chữ khớp tiếng phím,
mặt Phát sáng xanh với câu "Phát ơi, ra cầu đi" trích từ giọng chương 1 (bóp tiếng như qua loa), lặng rồi cú đập vào máy 13 ở cuối dãy.

Chạy: PYTHONPATH=. python phan-tich-ngach-moi/hook-may13.py  (cwd = outdoor-studio). Ghi stories/may-so-13/giong/hook5-may13.mp4 và hook5-may13-duoi.wav.
Quy tắc: cắt hình khớp mốc tiếng (1,3 / 2,6 / 4,4 s); ba gõ cách 0,3 s; lặng 3,9-4,4; cú đập trùng cắt hình ở 4,4; đuôi ngân tắt dần dựng riêng.
"""
import random, subprocess, shutil
from pathlib import Path
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageChops, ImageEnhance
from studio import cards

EXE = imageio_ffmpeg.get_ffmpeg_exe()
STORY = Path("stories/may-so-13")
OUT = STORY / "giong"
FPS, W, H = 30, 1080, 1920
BEATS = [  # (ảnh, bắt đầu, kết thúc, chữ, màu)
    ("canh-10", 0.0, 1.3, "3 GIỜ 13 PHÚT.", (255, 70, 60)),
    ("canh-14", 1.3, 2.6, "MÁY SỐ 13 TỰ BẬT", (238, 238, 240)),
    ("canh-12", 2.6, 4.4, "TIN NHẮN GÕ DỞ GỬI CHO TÔI", (238, 238, 240)),
    ("canh-22", 4.4, 5.9, "TÔI CHƯA KỂ TÊN CHO AI.", (255, 70, 60)),
]
TYPED = "Phát ơi, ra cầu đi..."
TYPE_AT = [1.3 + 0.3 * k for k in range(5)]  # mỗi nhát phím hiện thêm một chữ
FIRST, LAST = BEATS[0][0], BEATS[-1][0]
KNOCKS = [0.06, 0.34, 0.62]
VOICE = (84.58, 86.02)   # "Phát ơi, ra cầu đi" chương 1 (khách 13)
TOTAL = 5.9
TAIL = 3.5


def picture(name):
    path = next(STORY.joinpath("images").glob(name + ".*"))
    return cards.fit(path, H)


def wrap(draw, text, font, width):
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + [line]


def frame(index, images):
    t = index / FPS
    beat = next(b for b in BEATS if b[1] <= t < b[2] or b is BEATS[-1])
    name, start, end, text, color = beat
    local = (t - start) / (end - start)
    base = images[name]
    zoom = 1.04 + 0.14 * local  # lao dần vào hình
    size = (round(W * zoom), round(H * zoom))
    big = base.resize(size, Image.LANCZOS)
    shake = 0
    for k in KNOCKS:
        if name == FIRST and 0 <= t - k < 0.12:
            shake = 26 * (1 - (t - k) / 0.12)
    dx = random.uniform(-shake, shake) if shake else 0
    dy = random.uniform(-shake, shake) if shake else 0
    left, top = round((size[0] - W) / 2 + dx), round((size[1] - H) / 2 + dy)
    shot = big.crop((left, top, left + W, top + H))
    shot = ImageEnhance.Brightness(ImageEnhance.Contrast(shot).enhance(1.25)).enhance(0.9)
    if name == LAST and (index % 4 == 0):  # nhiễu màu như tín hiệu hỏng
        r, g, b = shot.split()
        shot = Image.merge("RGB", (ImageChops.offset(r, 14, 0), g, ImageChops.offset(b, -14, 0)))
    # vignette
    vign = Image.radial_gradient("L").resize((W, H)).point(lambda v: round(v * .85))
    shot = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), shot, vign)
    # nháy trắng/đỏ ở đầu mỗi cảnh cắt và mỗi nhát gõ
    flash = max([max(0, 1 - (t - k) / 0.08) for k in KNOCKS if name == FIRST and t >= k] + [max(0, 1 - (t - start) / 0.1) if name != FIRST else 0])
    if flash > 0:
        shot = Image.blend(shot, Image.new("RGB", (W, H), (255, 255, 255) if name != LAST else (200, 0, 0)), min(.6, flash * .6))
    # chữ lớn
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = cards.font("bold", 100 if name == FIRST else 88)
    lines = wrap(d, text, f, 820)
    y = 1390
    y += round(10 * (1 - min(1, local * 5)))  # chữ nảy vào
    for line in lines:
        d.text((W / 2, y), line, font=f, fill=(*color, 255), anchor="mm", stroke_width=8, stroke_fill=(5, 5, 8, 255))
        y += 108
    if name == "canh-14":  # khung chat tự gõ: mỗi nhát phím thêm một chữ
        words = TYPED.split()
        shown = " ".join(words[:sum(1 for k in TYPE_AT if t >= k)])
        box = ImageDraw.Draw(layer)
        box.rounded_rectangle((110, 560, 970, 760), 26, fill=(8, 20, 34, 215), outline=(90, 170, 255, 255), width=4)
        fb = cards.font("bold", 64)
        cursor = "|" if index % 10 < 6 else " "
        box.text((150, 660), shown + cursor, font=fb, fill=(150, 210, 255, 255), anchor="lm")
    out = shot.convert("RGBA")
    out.alpha_composite(layer)
    return out.convert("RGB")


def main():
    random.seed(7)
    images = {name: picture(name) for name, *_ in BEATS}
    frames = OUT / "hook-khung-may13"
    shutil.rmtree(frames, ignore_errors=True)
    frames.mkdir(parents=True)
    for i in range(round(TOTAL * FPS)):
        frame(i, images).save(frames / f"{i:03d}.jpg", quality=93)
    chain = []
    for i, k in enumerate(KNOCKS):  # đồng hồ điện tử bíp ba nhát khô
        chain.append(f"aevalsrc='0.9*sin(2*PI*2000*t)*lt(t,0.09)':d=0.15:s=44100,volume=1.1,adelay={round(k*1000)}|{round(k*1000)}[k{i}]")
    for i, k in enumerate([1.3, 2.6]):  # cú cắt hình: nhát phím đậm
        chain.append(f"aevalsrc='exp(-90*t)*(random(0)-0.5)*3+0.6*exp(-40*t)*sin(2*PI*140*t)':d=0.3:s=44100,highpass=f=300,volume=2.2,"
                     f"adelay={round(k*1000)}|{round(k*1000)}[k{i+3}]")
    graph = (";".join(chain) + ";" +
             "[k0][k1][k2][k3][k4]amix=inputs=5:normalize=0[knocks];"
             f"aevalsrc='0.35*sin(2*PI*55*t)+0.3*sin(2*PI*58.3*t)+0.12*sin(2*PI*233*t+1.2*sin(2*PI*0.7*t))':d={TOTAL+TAIL}:s=44100,"
             f"lowpass=f=380,afade=t=in:d=1.2,afade=t=out:st={TOTAL}:d={TAIL},volume=0.45,volume='if(between(t,3.9,4.4),0.03,1)':eval=frame[hum];"
             "anoisesrc=d=1.0:c=pink:a=0.7,bandpass=f=1800:w=900,afade=t=in:d=0.9,afade=t=out:st=0.92:d=0.08,"
             "adelay=100|100,volume=0.55[wind];"
             "anoisesrc=d=1.2:c=pink:a=0.7,bandpass=f=2200:w=1100,afade=t=in:d=1.1,afade=t=out:st=1.14:d=0.06,"
             "adelay=1450|1450,volume=0.7[wind2];"
             + "".join(f"aevalsrc='exp(-260*t)*(random(0)-0.5)*2.4':d=0.08:s=44100,highpass=f=1500,adelay={round(k*1000)}|{round(k*1000)}[p{j}];" for j, k in enumerate(TYPE_AT[1:])) +
             "[p0][p1][p2][p3]amix=inputs=4:normalize=0[page];"
             "anullsrc=r=44100:cl=mono,atrim=0:0.1[page2];"
             "aevalsrc='1.1*exp(-3.2*t)*sin(2*PI*(46-8*t)*t)+0.25*exp(-9*t)*(random(1)-0.5)':d=1.2:s=44100,"
             "aecho=0.8:0.6:60|130:0.4|0.25,adelay=4400|4400,volume=1.6[boom];"
             "aevalsrc='0.22*exp(-5*t)*(sin(2*PI*2093*t)+0.9*sin(2*PI*2217*t))*(1+0.6*sin(2*PI*31*t))':d=0.6:s=44100,"
             "adelay=4400|4400[screech];"
             f"[0:a]atrim={VOICE[0]}:{VOICE[1]},asetpts=PTS-STARTPTS,"
             "highpass=f=300,lowpass=f=2600,aecho=0.8:0.6:60|150:0.35|0.2,volume=3.0,adelay=2650|2650,asplit=2[v1][v2];"
             "[v2]highpass=f=3500,volume=0.6[breath];"
             "[knocks][hum][wind][wind2][page][page2][boom][screech][v1][breath]amix=inputs=10:normalize=0,alimiter=limit=0.95,"
             f"atrim=0:{TOTAL+TAIL}[a]")
    wav = OUT / "hook5-may13-dai.wav"
    r = subprocess.run([EXE, "-y", "-i", str(OUT / "chuong1.mp3"), "-filter_complex", graph, "-map", "[a]", "-ar", "44100", "-ac", "2", str(wav)], capture_output=True, text=True, errors="replace")
    if r.returncode:
        print(r.stderr[-1500:]); raise SystemExit(1)
    subprocess.run([EXE, "-y", "-framerate", str(FPS), "-i", str(frames / "%03d.jpg"), "-i", str(wav),
                    "-filter_complex", f"[1:a]atrim=0:{TOTAL},asetpts=PTS-STARTPTS[a]", "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "16",
                    "-pix_fmt", "yuv420p", "-r", str(FPS), "-video_track_timescale", "90000", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
                    "-t", str(TOTAL), str(OUT / "hook5-may13.mp4")], check=True, capture_output=True)
    subprocess.run([EXE, "-y", "-ss", str(TOTAL), "-i", str(wav), "-af", "afade=t=out:st=0.4:d=3.1", str(OUT / "hook5-may13-duoi.wav")], check=True, capture_output=True)
    print("ok")


main()
