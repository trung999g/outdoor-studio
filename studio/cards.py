"""Draw caption cards and turn pictures into slides, and render videos with Remotion."""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

from .common import CONFIG, STORIES, StudioError, read_json

FPS = 30
WIDTH, PHOTO, SHOT, HEIGHT = 1080, 1350, 1560, 1920  # SHOT: picture height inside the 9:16 video
PANEL, CORAL, WHITE = (11, 14, 22), (240, 146, 126), (238, 238, 240)
PICTURES = (".png", ".jpg", ".jpeg", ".webp")
FONTS = {
    "serif": ("timesbd.ttf", "DejaVuSerif-Bold.ttf"),
    "bold": ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"),
    "body": ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"),
}


# --- Cards ------------------------------------------------------------------

def font(kind, size):
    for name in FONTS[kind]:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    raise StudioError("Không tìm thấy phông chữ có tiếng Việt")


def wrap(draw, text, face, width):
    lines = []
    for word in text.split():
        if lines and draw.textlength(f"{lines[-1]} {word}", font=face) <= width:
            lines[-1] += " " + word
        else:
            lines.append(word)
    return lines


def fade(canvas, top, height):
    """Blend the picture into the dark panel."""
    strip = Image.linear_gradient("L").resize((canvas.width, height))
    canvas.paste(Image.new("RGBA", strip.size, (*PANEL, 255)), (0, top), strip)
    canvas.paste((*PANEL, 255), (0, top + height, canvas.width, canvas.height))


def scene_card(size, scene):
    """Transparent overlay: coral rule, scene title and the spoken line."""
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    tall = size[1] == HEIGHT
    text_width = 820 if tall else 960  # 9:16 leaves room for the buttons of TikTok and Shorts on the right (they start at x=918)
    draw = ImageDraw.Draw(canvas)
    heading, body = font("bold", 42 if tall else 38), font("body", 40 if tall else 33)
    title = wrap(draw, f"CẢNH {scene['n']:02d} · {scene['title'].upper()}", heading, text_width)
    lines = wrap(draw, scene["voiceover"], body, text_width)
    line_height, title_height = (54, 54) if tall else (45, 48)
    needed = 36 + len(title) * title_height + 16 + len(lines) * line_height + 40
    # TikTok and Shorts cover the bottom quarter (below y=1440) with title, channel name and sound, so end above y=1395.
    top = min(1090, 1395 - needed) if tall else min(970, size[1] - needed)
    fade(canvas, top - 170, 170)
    draw = ImageDraw.Draw(canvas)
    draw.line((60, top, 60 + text_width, top), fill=CORAL, width=3)
    if scene.get("label"):  # small place, time or name tag, as on the reference channel
        draw.text((60, top - 14), scene["label"].upper(), font=font("bold", 24), fill=CORAL, anchor="ls")
    y = top + 24
    for line in title:
        draw.text((60, y), line, font=heading, fill=CORAL)
        y += title_height
    y += 16
    for line in lines:
        draw.text((60, y), line, font=body, fill=WHITE)
        y += line_height
    return canvas


def subtitles(text, most=11):
    """Cut the narration into film subtitles: whole sentences or clauses, at most about `most` words each."""
    parts = []
    for clause in re.findall(r"[^.,?!:;…]+[.,?!:;…]*[\"”]?(?=\s|$)|\S+", text):
        words = clause.split()
        if parts and len(parts[-1]) + len(words) <= most and not parts[-1][-1].endswith((".", "?", "!")):
            parts[-1] += words
        else:
            pieces = -(-len(words) // most)
            size = -(-len(words) // pieces) if pieces else 0
            parts += [words[start:start + size] for start in range(0, len(words), size or 1)]
    return [" ".join(part) for part in parts if part]


def subtitle_card(size, text):
    """One film subtitle over a full-frame picture, above the buttons and titles of TikTok and Shorts."""
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    face = font("bold", 54)
    lines = wrap(draw, text, face, 800)
    y = 1385 - 72 * len(lines)
    for line in lines:
        draw.text((500, y), line, font=face, fill=WHITE, anchor="ma", stroke_width=5, stroke_fill=(6, 8, 12))
        y += 72
    return canvas


def closing_card(size, step):
    """The last card: asks for a like (step 0), then also for a subscription (step 1). Left of the buttons of TikTok and Shorts."""
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    fade(canvas, 860, 330)
    draw = ImageDraw.Draw(canvas)
    y = 1120
    for line in wrap(draw, "Cho mình động lực kể chuyện mới mỗi ngày", font("serif", 62), 800):
        draw.text((500, y), line, font=font("serif", 62), fill=WHITE, anchor="ma")
        y += 80
    for number, (word, left, right, colour) in enumerate((("LIKE", 120, 420, CORAL), ("ĐĂNG KÝ", 460, 880, (204, 32, 38)))):
        lit = number <= step
        draw.rounded_rectangle((left, 1330, right, 1440), 55, fill=colour if lit else (46, 50, 60))
        ink = (PANEL if not number else WHITE) if lit else (150, 154, 164)
        draw.text(((left + right) // 2, 1384), word, font=font("bold", 54), fill=ink, anchor="mm")
    return canvas


def cover_card(size, title, highlight, episode, chap="", film=False):
    """film: the cover of a long video. The picture fills the whole frame and only a soft shade sits under the lower title."""
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    tag, face = font("bold", 30), font("serif", 80)
    upper, mark = title.upper(), highlight.upper()
    before, _, after = upper.partition(mark)
    blocks = [(line, colour) for text, colour in ((before, WHITE), (mark, CORAL), (after, WHITE))
              for line in wrap(draw, text, face, 860 if size[1] == HEIGHT else 940)]
    top = min(850, 1260 - len(blocks) * 92) + (0 if size[1] == HEIGHT else 0)
    if film:
        top = 1090
        shade = Image.linear_gradient("L").resize((size[0], 1040)).point(lambda value: round(value * .93))
        canvas.paste(Image.new("RGBA", shade.size, (*PANEL, 255)), (0, size[1] - 1040), shade)
    else:
        fade(canvas, top - 260, 420)
    draw = ImageDraw.Draw(canvas)
    brand = CONFIG["channel"]["brand"]
    width = draw.textlength(brand, font=tag)
    middle = 175 if size[1] == HEIGHT else 46  # Shorts covers the top 8%
    draw.rectangle((size[0] / 2 - width / 2 - 26, middle - 28, size[0] / 2 + width / 2 + 26, middle + 28), fill=(*PANEL, 225))
    draw.text((size[0] / 2, middle), brand, font=tag, fill=WHITE, anchor="mm")
    y = top + 46
    for line, colour in blocks:
        draw.text((size[0] / 2, y), line, font=face, fill=colour, anchor="mm", stroke_width=3, stroke_fill=(8, 8, 12))
        y += 92
    # A solid badge: the episode number must be readable in the small grid of a profile page.
    number = font("bold", 60)
    half, middle = draw.textlength(episode, font=number) / 2 + 44, y + 30
    if episode:  # a long video's first cover has no number: it is one story
        draw.rounded_rectangle((size[0] / 2 - half, middle - 46, size[0] / 2 + half, middle + 46), 46, fill=CORAL)
        draw.text((size[0] / 2, middle - 2), episode, font=number, fill=PANEL, anchor="mm")
    if chap:  # the chapter's own name, so every episode of a story is named on its cover
        draw.text((size[0] / 2, middle + (92 if episode else 20)), chap.upper(), font=font("serif", 54), fill=WHITE, anchor="mm",
                  stroke_width=3, stroke_fill=(8, 8, 12))
    return canvas


# --- Video ------------------------------------------------------------------

def ffmpeg(*args, capture=False):
    import imageio_ffmpeg
    result = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-nostdin", "-y", *map(str, args)],
                            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1800)
    if result.returncode and not capture:
        raise StudioError("FFmpeg lỗi: " + " | ".join(result.stderr.strip().splitlines()[-3:]))
    return result.stderr


def inspect(path):
    """Read duration and size with ffmpeg alone, so ffprobe is not needed."""
    info = ffmpeg("-i", path, capture=True)
    clock = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info)
    size = re.search(r"Video:.*?(\d{3,4})x(\d{3,4})", info)
    if not clock or not size:
        raise StudioError(f"Không đọc được video {path.name}")
    hours, minutes, seconds = clock.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds), tuple(map(int, size.groups()))


def length(path):
    """Seconds of any sound or video file."""
    found = re.search(r"Duration: (\d+):(\d+):([\d.]+)", ffmpeg("-i", path, capture=True))
    if not found:
        raise StudioError(f"Không đọc được độ dài {path}")
    return int(found[1]) * 3600 + int(found[2]) * 60 + float(found[3])


def fit(path, height):
    with Image.open(path) as image:
        return ImageOps.fit(image.convert("RGB"), (WIDTH, height), Image.LANCZOS, centering=(0.5, 0.35))


def fog(target):
    """A wide strip of soft fog that repeats without a seam while it slides over a scene."""
    period, total = WIDTH * 2, Image.new("L", (WIDTH * 2, SHOT), 0)
    for cells, share in ((7, .6), (17, .4)):
        noise = Image.effect_noise((cells, cells), 110)
        wide = Image.new("L", (cells * 3, cells))
        for copy in range(3):  # three copies side by side make both edges of the middle one match
            wide.paste(noise, (copy * cells, 0))
        wide = wide.resize((period * 3, SHOT), Image.BICUBIC).filter(ImageFilter.GaussianBlur(period / cells / 4))
        layer = wide.crop((period, 0, period * 2, SHOT))
        total = ImageChops.add(total, layer.point(lambda value: round(value * share)))
    low = Image.linear_gradient("L").resize(total.size)  # thicker towards the ground
    alpha = ImageChops.multiply(total.point(lambda value: max(0, min(62, round((value - 108) * 1.3)))), low)
    layer = Image.new("RGBA", total.size, (176, 200, 208))
    layer.putalpha(alpha)
    strip = Image.new("RGBA", (period * 2, SHOT))
    for left in (0, period):
        strip.paste(layer, (left, 0))
    strip.save(target)
    return target


def browser(root):
    """The Chrome that renders the video: Remotion's own download if it unpacked, else Chrome installed on this PC.

    Remotion unpacks its browser inside video/node_modules, which fails on Windows when the folder path is very long.
    """
    own = list((root / "node_modules" / ".remotion").glob("chrome-headless-shell/*/*/*/chrome-headless-shell*"))
    if any(path.suffix in ("", ".exe") and path.is_file() for path in own):
        return []
    names = ["Google/Chrome/Application/chrome.exe", "Chromium/Application/chrome.exe"]
    for base in (os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)"), os.environ.get("LOCALAPPDATA")):
        for name in names:
            if base and (Path(base) / name).is_file():
                return [f"--browser-executable={Path(base) / name}", "--chrome-mode=chrome-for-testing"]
    for found in (shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chrome")):
        if found:
            return [f"--browser-executable={found}", "--chrome-mode=chrome-for-testing"]
    return []


def helpers(root):
    """Remotion's own programs, copied to a short folder when this project sits too deep for Windows to start them."""
    own = root / "node_modules" / "@remotion" / "compositor-win32-x64-msvc"
    if os.name != "nt" or len(str(own / "remotion.exe")) < 250:
        return []
    import tempfile
    long = "\\\\?\\" + str(own)
    version = read_json(root / "node_modules" / "remotion" / "package.json", {}).get("version", "0")
    short = Path(tempfile.gettempdir()) / f"outdoor-studio-remotion-{version}"
    names = [name for name in os.listdir(long) if name.endswith((".exe", ".dll"))]
    short.mkdir(exist_ok=True)
    for name in names:
        if not (short / name).is_file() or (short / name).stat().st_size != os.stat(f"{long}\\{name}").st_size:
            shutil.copyfile(f"{long}\\{name}", short / name)
    return [f"--binaries-directory={short}"]


def render(props, public, target, crf=20):
    """Render a whole video with Remotion (the video/ project). props is the composition's input, public the folder of its pictures."""
    npx, root = shutil.which("npx"), Path(__file__).resolve().parent.parent / "video"
    public, target = Path(public).resolve(), Path(target).resolve()  # remotion runs inside video/
    if not npx or not (root / "node_modules" / "remotion").is_dir():
        raise StudioError("Chưa cài Remotion: chạy `npm install` trong thư mục video/")
    (public / "props.json").write_text(json.dumps(props), encoding="utf-8")
    command = [npx, "remotion", "render", "src/index.ts", "Story", str(target), f"--props={public / 'props.json'}",
               f"--public-dir={public}", "--codec=h264", f"--crf={crf}", "--pixel-format=yuv420p", "--concurrency=4", "--offthreadvideo-video-threads=2", "--offthreadvideo-cache-size-in-bytes=800000000", "--log=error", *browser(root), *helpers(root)]
    done = subprocess.run(command, cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=3600)
    if done.returncode or not target.is_file():
        raise StudioError("Remotion dựng lỗi: " + (done.stderr or done.stdout)[:500])


def frames(name, index, count=8):
    """A contact sheet of evenly spaced frames from a post's video, so it can be judged without a separate player."""
    import tempfile
    folder = STORIES / name / f"bai-{index}"
    video = folder / "video.mp4"
    if not video.is_file():
        raise StudioError(f"Chưa có video bài {index} của {name}")
    found = re.search(r"Duration: (\d+):(\d+):([\d.]+)", ffmpeg("-i", video, capture=True))
    if not found:
        raise StudioError("Không đọc được độ dài video")
    length = int(found[1]) * 3600 + int(found[2]) * 60 + float(found[3])
    target = folder / "khung-hinh.jpg"
    with tempfile.TemporaryDirectory() as temp:
        parts = []
        for number in range(count):
            part = Path(temp) / f"{number}.jpg"
            ffmpeg("-ss", f"{length * (number + 0.5) / count:.2f}", "-i", video, "-frames:v", 1, "-vf", "scale=270:-1", part)
            parts += ["-i", part]
        ffmpeg(*parts, "-filter_complex", f"hstack={count}", target)
    return {"file": str(target.relative_to(STORIES)), "seconds": round(length, 1)}
