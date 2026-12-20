"""Dán nhãn kênh vào từng phân cảnh của phim xe-giuong-35-nguoi để chống sao chép: chữ mờ, đổi vị trí theo từng cảnh.

Chạy: PYTHONPATH=. python phan-tich-ngach-moi/dan-nhan-xe.py  (cwd = outdoor-studio)
Đọc giong/phim-day-du-v1.mp4, ghi giong/phim-day-du-v2.mp4 (hình dựng lại crf 15, tiếng giữ nguyên).
Nhãn: "CHUYẾN THUYỀN ÂM PHỦ · @thuyenamphu.ve02". Bìa các chương đã có nhãn riêng nên không dán thêm.
"""
import json, re, subprocess
import imageio_ffmpeg
EXE = imageio_ffmpeg.get_ffmpeg_exe()
D = "stories/xe-giuong-35-nguoi/"; G = D + "giong/"
COVER = 2.5
FONT = "C\\:/Windows/Fonts/segoeuib.ttf"
TEXT = "CHUYẾN THUYỀN ÂM PHỦ  ·  @thuyenamphu.ve02"
POS = [("50", "190"), ("w-text_w-50", "190"), ("50", "250"), ("w-text_w-50", "250")]  # chi o vung dinh, tranh mat nhan vat  # tránh nút TikTok bên phải dưới và thanh trên


def duration(path):
    t = subprocess.run([EXE, "-i", path], capture_output=True, text=True, errors="replace").stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", t).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def main():
    times = json.load(open(D + "thoi-gian.json", encoding="utf-8"))
    hook = duration(G + "hook5-xe.mp4")
    segments = [(0.0, hook)]
    cursor = hook
    for i in range(1, 5):
        length = duration(G + f"video-chuong{i}-sfx2{'-hook5' if i == 1 else ''}.mp4")
        scenes = times[i - 1]["canh"]
        for k, sc in enumerate(scenes):
            a = cursor + COVER + sc["tu"]
            b = cursor + (COVER + scenes[k + 1]["tu"] if k + 1 < len(scenes) else length)
            segments.append((a, b))
        cursor += length
    filters = []
    for n, (a, b) in enumerate(segments):
        x, y = POS[n % 4]
        filters.append(f"drawtext=fontfile='{FONT}':text='{TEXT}':fontsize=34:fontcolor=white@0.55:shadowcolor=black@0.6:shadowx=2:shadowy=2:"
                       f"x={x}:y={y}:enable='between(t,{a:.2f},{b:.2f})'")
    open(G + "nhan-xe.txt", "w", encoding="utf-8").write(",".join(filters))
    r = subprocess.run([EXE, "-y", "-i", G + "phim-day-du-v1.mp4", "-/filter:v", G + "nhan-xe.txt", "-c:v", "libx264", "-crf", "15",
                        "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", G + "phim-day-du-v2.mp4"],
                       capture_output=True, text=True, errors="replace")
    if r.returncode:
        print(r.stderr[-1500:]); raise SystemExit(1)
    print("xong", len(segments), "đoạn", duration(G + "phim-day-du-v2.mp4"))


main()
