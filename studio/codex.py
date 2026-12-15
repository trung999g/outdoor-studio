"""Codex makes the pictures. Each one is a separate Codex run, so several can be drawn side by side.

A run can only read: the picture is made by Codex's own image tool, and this code copies it out.
"""
import json
import os
import pathlib
import re
import shutil
import subprocess
import threading

from .common import CONFIG, ROOT, STORIES, StudioError
from .cards import Image

HOME = pathlib.Path(os.getenv("CODEX_HOME", pathlib.Path.home() / ".codex"))
SAMPLES = ROOT / "data" / "mau"
ORDER = """Make exactly one image with your built-in image_gen tool, in one call. Run no shell command, write no file, do not draw with code.
Pass every attached file below in referenced_image_paths, in this order:
{paths}
Give the tool the whole BRIEF word for word as its prompt. Do not shorten it, soften it or add ideas. If the tool refuses, answer with its reason in one line. Otherwise answer only: done.

BRIEF
{brief}"""


class Busy(StudioError):
    """The ChatGPT plan has no allowance left for now."""


def program():
    found = sorted(pathlib.Path(os.getenv("LOCALAPPDATA", "")).glob("OpenAI/Codex/bin/*/codex.exe"), key=lambda path: path.stat().st_mtime)
    path = str(found[-1]) if found else shutil.which("codex")
    if not path:
        raise StudioError("Không tìm thấy Codex trên máy. Cài ứng dụng Codex và đăng nhập ChatGPT")
    return path


def style_board():
    """The sample channel's pictures without their captions: the look every picture must match."""
    board = SAMPLES / "phong-cach.jpg"
    if not board.is_file():
        slides = [SAMPLES / f"{number:02d}.jpg" for number in CONFIG["codex"]["style_slides"]]
        if not all(path.is_file() for path in slides):
            raise StudioError("Thiếu ảnh mẫu phong cách trong data/mau")
        canvas = Image.new("RGB", (3 * 680, -(-len(slides) // 3) * 540))
        for position, path in enumerate(slides):
            with Image.open(path) as image:
                width, height = image.size
                part = image.convert("RGB").crop((0, 0, width, round(height * .63))).resize((680, 535))
            canvas.paste(part, (position % 3 * 680, position // 3 * 540))
        canvas.save(board, quality=93)
    return board


def allowance(thread):
    """Share of the weekly ChatGPT allowance already used, as Codex last reported it."""
    for path in (HOME / "sessions").rglob(f"*{thread}*.jsonl"):
        found = re.findall(r'"secondary":\{"used_percent":([\d.]+)', path.read_text(encoding="utf-8", errors="replace"))
        if found:
            return float(found[-1])
    return None


def draw(brief, references, target, started=lambda thread: None):
    """Draw one picture into target, in the background: `codex exec` leaves no chat in the Codex app.

    Returns the share of the weekly allowance used.
    """
    paths = [str(pathlib.Path(path).resolve()) for path in references]
    order = ORDER.format(paths="\n".join(f"{number}. {path}" for number, path in enumerate(paths, 1)), brief=brief)
    work = STORIES / "codex"
    work.mkdir(parents=True, exist_ok=True)
    run = subprocess.Popen([program(), "exec", "--ignore-user-config", "--skip-git-repo-check", "--json", "-s", "read-only",
                            "-c", 'approval_policy="never"', "-c", f'model_reasoning_effort="{CONFIG["codex"]["effort"]}"',
                            "-C", str(work), *(part for path in paths for part in ("-i", path)), "-"],
                           stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                           encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    timer = threading.Timer(CONFIG["codex"]["timeout_minutes"] * 60, run.kill)
    timer.start()
    thread, said = "", []
    try:
        run.stdin.write(order)
        run.stdin.close()
        for line in run.stdout:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("type") == "thread.started":
                thread = event["thread_id"]
                started(thread)
            elif event.get("type") in ("error", "turn.failed"):
                said.append(str(event.get("message") or event.get("error", "")))
            elif event.get("item", {}).get("type") == "agent_message":
                said.append(event["item"].get("text", ""))
    except OSError as error:
        said.append(f"Codex dừng giữa chừng ({type(error).__name__})")
    finally:
        timer.cancel()
        run.kill()
        run.wait()
    if collect(thread, target):
        return allowance(thread)
    reason = " ".join(said[-2:])[:300] or "Codex dừng mà không trả ảnh"
    raise (Busy if re.search(r"usage limit|rate limit|quota|too many requests", reason, re.I) else StudioError)(reason)


def collect(thread, target):
    """Copy the newest picture of a Codex run into the story. False when it made none."""
    found = sorted((HOME / "generated_images" / thread).glob("*.png"), key=lambda path: path.stat().st_mtime) if thread else []
    if not found:
        return False
    with Image.open(found[-1]) as image:
        if min(image.size) < 800:
            return False
        target.parent.mkdir(parents=True, exist_ok=True)
        image.convert("RGB").save(target)
    return True
