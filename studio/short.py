"""The YouTube Short of a finished post: the same video, small enough to upload, with a dark ambient track.

The music is the channel's licensed track ("music" in studio.config.json); its credit goes into the description,
because the licence requires it. stories/<story>/nhac.mp3 replaces it for one story, with its credit in nhac.txt.
Without any file the track is synthesised here. TikTok's own sounds may not be used on YouTube.
"""
import hashlib
import zlib

from pathlib import Path

from . import cards, jobs, story
from .common import CONFIG, STORIES, StudioError, edit_json, log

LIMIT = 9_500_000  # the browser tool takes less than 10 MB per upload
LONGEST = 180  # seconds; a longer vertical video is not a Short
NOTES = (110.0, 103.83, 98.0, 116.54)  # low A, G sharp, G, B flat: one per story


def ambient(name, first=1):
    """FFmpeg inputs and filter for slow drones, wind and a distant bell. All posts of a story share one key.

    `first` is the index of the drone among the ffmpeg inputs (the video is input 0).
    """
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
    drone, noise, ring = first, first + 1, first + 2
    graph = (f"[{noise}:a]highpass=f=180,lowpass=f=900,tremolo=f=0.11:d=0.75,volume=0.9,aformat=channel_layouts=stereo[wind];"
             f"[{ring}:a]aecho=0.8:0.7:420|790:0.45|0.3,aformat=channel_layouts=stereo[bell];"
             f"[{drone}:a][wind][bell]amix=inputs=3:normalize=0[mix]")
    return [part.replace(",17)", "\\,17)") if "mod(" in part else part for part in inputs], graph


def layered(name, track):
    """The licensed track with a cold bed under it: low drone, wind, a far bell and slow low stings that ring out and echo.

    Only stories that start after this was added use it (see `lock_sound`), so that all episodes of a story sound alike.
    """
    inputs, graph = ambient(name, 2)
    stings = "+".join(f"0.45*exp(-1.1*mod(t+{shift}\\,{every}))*sin(2*PI*{pitch}*mod(t+{shift}\\,{every}))"
                      for shift, every, pitch in ((7, 23, 73.4), (15, 31, 55.0)))
    inputs = ["-stream_loop", -1, "-i", track, *inputs, "-f", "lavfi", "-i", f"aevalsrc={stings}:s=48000"]
    graph = graph.replace("[mix]", "[bed]")
    graph += (";[5:a]aecho=0.8:0.6:700|1300:0.5|0.35,aformat=channel_layouts=stereo[sting]"
              ";[1:a]volume=0.8,aformat=channel_layouts=stereo[track]"
              ";[track][bed][sting]amix=inputs=3:normalize=0[mix]")
    return inputs, graph


def music(name):
    """The track for a story and the credit its licence asks for."""
    own, credit = STORIES / name / "nhac.mp3", STORIES / name / "nhac.txt"
    if own.is_file():
        return own, credit.read_text(encoding="utf-8").strip() if credit.is_file() else ""
    shared = CONFIG.get("music", {})
    path = Path(__file__).resolve().parent.parent / shared.get("file", "")
    return (path, shared["credit"]) if path.is_file() else (None, "")


def lock_sound(name, track, data):
    """Every episode of a story keeps the sound of the episode before it."""
    sound = hashlib.sha256(track.read_bytes()).hexdigest()[:16] if track else "tong-hop"
    locked = data.setdefault("sound", {})
    first = "youtube" not in locked
    if locked.setdefault("youtube", sound) != sound:
        raise StudioError("Các tập của một truyện phải dùng đúng một âm thanh; nhạc hiện tại khác nhạc của tập trước")
    if first:   # the first episode decides; stories made before the layers existed keep the plain track
        locked["layers"] = bool(CONFIG.get("music", {}).get("layers"))
    return bool(locked.get("layers"))


def words(made, post, index, credit):
    """Title and description. A story may carry its own under posts[].youtube: {"title", "text"}."""
    own, last = post.get("youtube", {}), index == len(made["posts"])
    title = own.get("title") or f"{made['title']} | Tập {index}{' (Cuối)' if last else ''}"
    call = "Đăng ký để lên chuyến sau." if last else f"Đăng ký để xem Tập {index + 1}."
    tags = " ".join(CONFIG["story"]["hashtags"][:4])
    text = "\n\n".join(filter(None, (own.get("text"), call, "Truyện hư cấu. Hình ảnh tạo bằng AI.", credit, f"#shorts {tags}")))
    if len(title) > 100:
        raise StudioError(f"Tiêu đề YouTube dài {len(title)} ký tự, tối đa 100")
    return title, text


def make(name, index):
    """Write short.mp4 and short.txt beside the slides of a post that has passed the final check."""
    index = int(index)
    made, folder = story.load(name), STORIES / name / f"bai-{index}"
    if jobs.state(name)["posts"].get(str(index), {}).get("status") not in ("cho-duyet", "da-duyet", "da-hen", "da-dang"):
        raise StudioError("Bài chưa qua kiểm cuối")
    source, target, draft = folder / "video.mp4", folder / "short.mp4", folder / "short-nhap.mp4"
    seconds, _ = cards.inspect(source)
    if seconds > LONGEST:
        raise StudioError(f"Video dài {seconds:.0f} giây, Short tối đa {LONGEST} giây")
    track, credit = music(name)
    with edit_json(jobs.state_path(name)) as data:
        thick = lock_sound(name, track, data)
    title, text = words(made, made["posts"][index - 1], index, credit)
    if track and thick:
        inputs, graph = layered(name, track)
    else:
        inputs, graph = (["-stream_loop", -1, "-i", track], "[1:a]anull[mix]") if track else ambient(name)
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
    (folder / "short.txt").write_text(f"{title}\n\n{text}\n", encoding="utf-8")
    log(f"Đã tạo {target.relative_to(STORIES)}: {length:.0f} giây, {target.stat().st_size / 1e6:.1f} MB")
