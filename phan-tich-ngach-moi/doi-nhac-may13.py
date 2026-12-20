"""Đổi nhạc nền phim may-so-13 sang nhạc CC0 (không cần ghi nguồn): dựng lại tiếng, hình chép nguyên từ phim-day-du-v3.mp4."""
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import imageio_ffmpeg
import numpy as np
EXE = imageio_ffmpeg.get_ffmpeg_exe()
G = "stories/may-so-13/giong/"
OLD, NEW = G + "phim-day-du-v3.mp4", G + "phim-day-du-v4.mp4"
MUSIC = "data/nhac/cc0/Hidden Truth.mp3"
COVER, LEVEL = 2.5, float(sys.argv[1]) if len(sys.argv) > 1 else -22.5


def run(args):
    r = subprocess.run([EXE, "-y", "-hide_banner", *args], capture_output=True, text=True, errors="replace")
    if r.returncode:
        print(r.stderr[-1500:]); raise SystemExit(1)
    return r.stderr


def length(path):
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", subprocess.run([EXE, "-i", path], capture_output=True, text=True, errors="replace").stderr).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def chapter(n):
    long = length(G + f"video-chuong{n}-sfx2{'-hook5' if n == 1 else ''}.mp4")
    run(["-i", G + f"chuong{n}.mp3", "-stream_loop", "-1", "-i", MUSIC, "-filter_complex",
         f"[0:a]aresample=44100,aformat=channel_layouts=stereo,volume=1.35,adelay={COVER * 1000:.0f}|{COVER * 1000:.0f},apad[v];"
         f"[1:a]aresample=44100,aformat=channel_layouts=stereo,highpass=f=60,loudnorm=I={LEVEL}:TP=-6:LRA=6,aresample=44100,afade=t=in:d=3,afade=t=out:st={long - 4:.2f}:d=4[m];"
         "[v][m]amix=inputs=2:normalize=0[a]", "-map", "[a]", "-t", f"{long:.3f}", G + f"moi-{n}.wav"])
    run(["-i", G + f"moi-{n}.wav", "-/filter_complex", G + f"sfx-{n}.txt", "-map", "[a]", "-ar", "44100", G + f"moi-{n}-sfx.wav"])
    return long


def pcm(path, rate=8000):
    return np.frombuffer(subprocess.run([EXE, "-v", "error", "-i", path, "-ac", "1", "-ar", str(rate), "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32)


with ThreadPoolExecutor(4) as pool:
    longs = list(pool.map(chapter, (1, 2, 3, 4)))
hook = length(G + "hook5-may13.mp4")
LATE = (.0725, .1116, .1375, .1819)  # measured against the old film: joining the parts had moved them by this much
starts = [hook + sum(longs[:i]) + LATE[i] for i in range(4)]
delay = lambda s: f"adelay={round(s * 1000)}|{round(s * 1000)}"
graph = f"[0:a]aresample=44100,aformat=channel_layouts=stereo,{delay(LATE[0])},apad[h];" + f"[1:a]aresample=44100,aformat=channel_layouts=stereo,{delay(starts[0])}[d];"
graph += "".join(f"[{i + 2}:a]aformat=channel_layouts=stereo,{delay(s)}[c{i}];" for i, s in enumerate(starts))
graph += "[h][d][c0][c1][c2][c3]amix=inputs=6:normalize=0,volume=-2.5dB,alimiter=limit=0.84:level=0[a]"
run(["-i", G + "hook5-may13.mp4", "-i", G + "hook5-may13-duoi.wav", *(x for n in (1, 2, 3, 4) for x in ("-i", G + f"moi-{n}-sfx.wav")),
     "-i", OLD, "-filter_complex", graph, "-map", "6:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
     "-t", f"{length(OLD):.3f}", "-movflags", "+faststart", NEW])
a, b = pcm(OLD), pcm(NEW)
print("dai", len(a) / 8000, len(b) / 8000, "moc chuong", [round(s, 2) for s in starts])
for at in (2, 60, 170, 300, 420, 465):  # the voice must sit exactly where it was
    x, y = a[at * 8000:(at + 10) * 8000], b[at * 8000:(at + 10) * 8000]
    x, y = x[:min(len(x), len(y))], y[:min(len(x), len(y))]
    c = np.fft.irfft(np.fft.rfft(x, 2 * len(x)) * np.conj(np.fft.rfft(y, 2 * len(x))))
    k = int(np.argmax(c)); k = k if k < len(x) else k - 2 * len(x)
    print(f"giay {at}: lech {k / 8:.1f} ms, giong nhau {c.max() / (np.linalg.norm(x) * np.linalg.norm(y) + 1):.2f}")
db = lambda v: 20 * np.log10(np.sqrt(np.mean(v ** 2)) / 32768 + 1e-9)
for n, s in enumerate(starts, 1):
    seg = b[int(s * 8000):int((s + longs[n - 1]) * 8000)]; w = np.array([db(seg[i:i + 1600]) for i in range(0, len(seg) - 1600, 1600)])
    print(f"chuong {n}: loi {np.percentile(w, 80):.1f} dB, quang nghi {np.percentile(w, 8):.1f} dB")
print([l.strip() for l in run(["-i", NEW, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]).splitlines() if re.search(r"^\s+(I|Peak):", l)][-2:])
