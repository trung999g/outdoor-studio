"""Ghep phim day du xe giuong: hook5-xe + chuong 1 (tron duoi hook) + chuong 2-4 (sfx2) -> phim-day-du-v1.mp4 (chua dan nhan)."""
import subprocess
import imageio_ffmpeg
EXE = imageio_ffmpeg.get_ffmpeg_exe()
G = "stories/xe-giuong-35-nguoi/giong/"
def run(args):
    r = subprocess.run([EXE, "-y"] + args, capture_output=True, text=True, errors="replace")
    if r.returncode:
        print(r.stderr[-1500:]); raise SystemExit(1)
run(["-i", G + "video-chuong1-sfx2.mp4", "-i", G + "hook5-xe-duoi.wav", "-filter_complex",
     "[0:a][1:a]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]", "-map", "0:v", "-map", "[a]",
     "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", G + "video-chuong1-sfx2-hook5.mp4"])
names = ["hook5-xe.mp4", "video-chuong1-sfx2-hook5.mp4", "video-chuong2-sfx2.mp4", "video-chuong3-sfx2.mp4", "video-chuong4-sfx2.mp4"]
open(G + "noi-xe.txt", "w", encoding="utf-8").write("".join(f"file '{n}'\n" for n in names))
run(["-f", "concat", "-safe", "0", "-i", G + "noi-xe.txt", "-c", "copy", G + "phim-day-du-v1.mp4"])
print("xong v1")
