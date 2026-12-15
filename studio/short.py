"""The YouTube Short of a finished post: the same video, small enough to upload, with a dark ambient track.

The track is synthesised here, so it has no owner and no copyright claim. TikTok's own sounds may not be
used on YouTube. To use other music, put a file the channel has the rights to at stories/<story>/nhac.mp3.
"""
import zlib

from . import cards, jobs, story
from .common import STORIES, StudioError, log

LIMIT = 9_500_000  # the browser tool takes less than 10 MB per upload
LONGEST = 180  # seconds; a longer vertical video is not a Short
NOTES = (110.0, 103.83, 98.0, 116.54)  # low A, G sharp, G, B flat: one per story


def ambient(name):
    """FFmpeg inputs and filter for slow drones, wind and a distant bell. All posts of a story share one key."""
    seed = zlib.crc32(name.encode())
    low = NOTES[seed % len(NOTES)]
    slow = lambda rate, phase: f"(0.55+0.45*sin(2*PI*{rate}*t+{phase}))"
    tone = lambda level, pitch: f"{level}*sin(2*PI*{pitch:.3f}*t)"
    drone = lambda shift: (f"{tone(.20, low / 2 + shift)}+{tone(.17, low + shift)}+{tone(.12, low * 1.498 - shift)}*{slow(.043, 1)}"
                           f"+{tone(.09, low * 2.378 + shift)}*{slow(.031, 3)}+{tone(.05, low * 4 - shift)}*{slow(.067, 5)}")
    since = "mod(t+9,17)"
    bell = "+".join(f"{level}*exp(-{fade}*{since})*sin(2*PI*{low * ratio:.2f}*{since})"
                    for level, fade, ratio in ((.10, .55, 4), (.06, .8, 8.2), (.03, 1.3, 11.9)))
    inputs = ["-f", "lavfi", "-i", f"aevalsrc={drone(0)}|{drone(.35)}:s=48000", "-f", "lavfi", "-i", f"anoisesrc=color=brown:r=48000:seed={seed}",
              "-f", "lavfi", "-i", f"aevalsrc={bell}:s=48000"]
    graph = ("[2:a]highpass=f=180,lowpass=f=900,tremolo=f=0.11:d=0.75,volume=0.9,aformat=channel_layouts=stereo[wind];"
             "[3:a]aecho=0.8:0.7:420|790:0.45|0.3,aformat=channel_layouts=stereo[bell];"
             "[1:a][wind][bell]amix=inputs=3:normalize=0[mix]")
    return [part.replace(",17)", "\\,17)") if "mod(" in part else part for part in inputs], graph


def make(name, index):
    """Write short.mp4 and short.txt beside the slides of a post that has passed the final check."""
    index = int(index)
    made, folder = story.load(name), STORIES / name / f"bai-{index}"
    if jobs.state(name)["posts"].get(str(index), {}).get("status") not in ("cho-duyet", "da-duyet", "da-dang"):
        raise StudioError("Bài chưa qua kiểm cuối")
    source, target, draft = folder / "video.mp4", folder / "short.mp4", folder / "short-nhap.mp4"
    seconds, _ = cards.inspect(source)
    if seconds > LONGEST:
        raise StudioError(f"Video dài {seconds:.0f} giây, Short tối đa {LONGEST} giây")
    own = STORIES / name / "nhac.mp3"
    inputs, graph = (["-stream_loop", -1, "-i", own], "[1:a]anull[mix]") if own.is_file() else ambient(name)
    graph += f";[mix]loudnorm=I=-16:TP=-1.5:LRA=9,afade=t=in:d=1.5,afade=t=out:st={seconds - 3:.2f}:d=3,aresample=48000[a]"
    rate = round((LIMIT * 8 / seconds - 112_000) * .93)  # bits per second left for the picture
    cards.ffmpeg("-i", source, *inputs, "-filter_complex", graph, "-map", "0:v", "-map", "[a]", "-t", f"{seconds:.2f}",
                 "-c:v", "libx264", "-preset", "slow", "-crf", 23, "-maxrate", rate, "-bufsize", rate * 2, "-pix_fmt", "yuv420p",
                 "-c:a", "aac", "-b:a", "112k", "-movflags", "+faststart", draft)
    length, shape = cards.inspect(draft)
    if draft.stat().st_size >= LIMIT or shape != (cards.WIDTH, cards.HEIGHT) or abs(length - seconds) > 1:
        draft.unlink()
        raise StudioError("Bản Short dựng lỗi")
    draft.replace(target)
    title, _, rest = made["posts"][index - 1]["caption"].partition("\n")
    (folder / "short.txt").write_text(f"{title[:91]} #shorts\n\n{rest}\n", encoding="utf-8")
    log(f"Đã tạo {target.relative_to(STORIES)}: {length:.0f} giây, {target.stat().st_size / 1e6:.1f} MB")
