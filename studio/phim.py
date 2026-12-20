"""Finished long films: registered once, then given the film hour like any other post.

`add` accepts a finished file together with its post text and refuses text that breaks the channel's rules, so nothing
has to be checked by hand at the posting hour. Everything is kept in `stories/<story>/phim.json`; the text Claude writes
is `stories/<story>/phim-bai.json`: {"tiktok": {"text"}, "youtube": {"title", "text"}}.
"""
import re
from pathlib import Path

from . import cards, ops
from .common import STORIES, StudioError, edit_json, now, parse_time, read_json

NAME, TEXT = "phim.json", "phim-bai.json"
LINKS = {"tiktok": r"https://(www\.)?tiktok\.com/@[\w.]+/video/\d+.*",
         "youtube": r"https://((www\.)?youtube\.com/watch\?v=|youtu\.be/)[\w-]{11}([?&].*)?"}
BANNED = {"AI": r"\bAI\b", "hư cấu": r"hư cấu", "#shorts": r"#shorts?\b", "chỗ chưa điền": r"\(điền|\(ghi theo"}


def text_problems(text):
    """What is wrong with the words of a film's posts."""
    title, long, short = text.get("youtube", {}).get("title", ""), text.get("youtube", {}).get("text", ""), text.get("tiktok", {}).get("text", "")
    problems = [f"thiếu {name}" for name, value in (("youtube.title", title), ("youtube.text", long), ("tiktok.text", short)) if not value.strip()]
    if len(title) > 100:
        problems.append("tiêu đề YouTube dài quá 100 ký tự")
    problems += [f"có {name}" for name, shape in BANNED.items() if re.search(shape, f"{title}\n{long}\n{short}", 0 if name == "AI" else re.I)]
    marks = [sum(int(part) * 60 ** power for power, part in enumerate(reversed(clock.split(":")))) for clock in re.findall(r"(?m)^(\d+(?::\d\d){1,2}) ", long)]
    if marks != sorted(set(marks)) or marks[:1] != [0]:
        problems.append("mốc chương phải bắt đầu từ 0:00 và tăng dần")
    return problems


def add(name, file):
    """Claude checked the finished film; it now waits for the next film hour."""
    path, folder = Path(file).resolve(), STORIES / name
    if not path.is_file():
        raise StudioError(f"Không có tệp phim {path.name}")
    problems = text_problems(read_json(folder / TEXT, {}))
    seconds, shape = cards.inspect(path)
    if shape != (cards.WIDTH, cards.HEIGHT):
        problems.append(f"khung hình {shape}")
    if problems:
        raise StudioError("Phim chưa sẵn sàng: " + "; ".join(problems))
    with edit_json(folder / NAME) as film:
        if film.get("tiktok_at") or film.get("youtube_at"):
            raise StudioError("Phim đã hẹn giờ hoặc đã đăng rồi")
        film.update(file=str(path), seconds=round(seconds, 1), ready_at=now().isoformat())
    ops.note("phim-xong", name)


def every():
    """Registered films by story name, the oldest first."""
    found = {path.parent.name: read_json(path) for path in STORIES.glob(f"*/{NAME}")}
    return dict(sorted(found.items(), key=lambda item: (item[1].get("ready_at", ""), item[0])))


def scheduled(name, platform, when):
    """The film is uploaded and the platform itself will publish it at `when` (ISO time)."""
    if platform not in LINKS:
        raise StudioError("Nơi đăng phải là tiktok hoặc youtube")
    if parse_time(when) <= now():
        raise StudioError("Giờ hẹn đã qua")
    if name not in every():
        raise StudioError("Phim chưa được ghi nhận bằng lệnh phim")
    with edit_json(STORIES / name / NAME) as film:
        if film.get(f"{platform}_at"):
            raise StudioError(f"Phim đã có giờ trên {platform} rồi")
        film[f"{platform}_at"] = parse_time(when).isoformat()
    ops.note("phim-hen", f"{name} {platform} {when}")


def posted(name, url):
    """Write down where a film went live, once for each platform."""
    platform = next((platform for platform, shape in LINKS.items() if re.fullmatch(shape, url)), None)
    if not platform:
        raise StudioError("Liên kết phải là video TikTok hoặc video thường trên YouTube (không phải Shorts)")
    if name not in every():
        raise StudioError("Phim chưa được ghi nhận bằng lệnh phim")
    with edit_json(STORIES / name / NAME) as film:
        if film.get(f"{platform}_url"):
            raise StudioError(f"Phim đã đăng trên {platform} rồi")
        film[f"{platform}_url"] = url
        film.setdefault(f"{platform}_at", now().isoformat())  # a scheduled film went live at its hour
    ops.note("phim-dang", f"{name} {platform}")
