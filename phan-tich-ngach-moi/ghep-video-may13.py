"""Dựng video từng chương của may-so-13 khớp giọng đọc rồi nối thành video dài.

Dùng: python phan-tich-ngach-moi/ghep-video.py [chương ...]   (bỏ trống = cả 4 chương rồi nối)
Cần: ảnh bìa và 15 cảnh của chương đã vẽ xong, stories/may-so-13/thoi-gian.json (chia-thoi-gian.py), giong/chuongN.mp3.
Mỗi cảnh đổi hình đúng mốc bắt đầu lời của nó; bìa 2,5 giây ở đầu, giọng đọc vào sau bìa.
"""
import json, subprocess, sys
from pathlib import Path
import imageio_ffmpeg
from studio import story

# canh-11 da het luot ve lai ma van ve khach 13 ngoi go phim (sai truyen: "khong ban tay nao cham phim"):
# trong phim dung canh-01 (Phat nhin man hinh may 13 sang xanh co tin nhan go do), khong dung khung dong cua canh-11.
_picture = story.picture
SWAP = {"canh-11": "canh-01", "dong-11": None}
story.picture = lambda folder, name: (None if SWAP.get(name, name) is None else _picture(folder, SWAP.get(name, name)))

COVER = 2.5
MUSIC = Path("data/nhac/Ghost-Story.mp3")   # Kevin MacLeod "Ghost Story", CC BY 4.0, eerie and ghostly
MUSIC_VOLUME = 0.13


def add_music(source, target):
    """Mix the dark ambient track very low under the narration (looped, faded in and out); the picture is copied."""
    length = float(subprocess.run([exe, "-i", str(source)], capture_output=True, text=True).stderr
                   .split("Duration:")[1].split(",")[0].split(":")[-1]) + 60 * int(subprocess.run([exe, "-i", str(source)], capture_output=True, text=True).stderr.split("Duration:")[1].split(",")[0].split(":")[-2])
    graph = (f"[1:a]volume={MUSIC_VOLUME},afade=t=in:d=3,afade=t=out:st={length - 4:.2f}:d=4,aformat=channel_layouts=stereo[m];"
             "[0:a]volume=1.35,aformat=channel_layouts=stereo[v];[v][m]amix=inputs=2:normalize=0:duration=first[a]")
    subprocess.run([exe, "-y", "-i", str(source), "-stream_loop", "-1", "-i", str(MUSIC), "-filter_complex", graph,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", f"{length:.2f}", str(target)],
                   check=True, capture_output=True)

folder = Path("stories/may-so-13")
made = story.load("may-so-13")
timing = json.load(open(folder / "thoi-gian.json", encoding="utf-8"))
wanted = [int(x) for x in sys.argv[1:]] or [1, 2, 3, 4]
exe = imageio_ffmpeg.get_ffmpeg_exe()
for number in wanted:
    scenes = timing[number - 1]["canh"]
    post = made["posts"][number - 1]
    post["episode"] = "" if number == 1 else f"CHƯƠNG {number}"  # one long film, not four episodes
    assert len(scenes) == len(post["scenes"])
    seconds = [COVER] + [round(s["den"] - s["tu"], 3) for s in scenes]
    seconds[1] = round(scenes[0]["den"] - 0.0, 3)  # the first scene starts with the voice
    story.video(made, folder, number, seconds=seconds, voice=str(folder / "giong" / f"chuong{number}.mp3"),
                target=folder / "giong" / f"video-chuong{number}.mp4")
    add_music(folder / "giong" / f"video-chuong{number}.mp4", folder / "giong" / f"video-chuong{number}-nhac.mp4")
    print("xong chương", number, flush=True)
if wanted == [1, 2, 3, 4]:
    listing = folder / "giong" / "noi.txt"
    listing.write_text("".join(f"file 'video-chuong{n}-nhac.mp4'\n" for n in wanted), encoding="utf-8")
    subprocess.run([exe, "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(folder / "giong" / "video-day-du.mp4")],
                   check=True, capture_output=True)
    print("đã nối video-day-du.mp4")
