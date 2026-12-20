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
import time

from .common import CONFIG, ROOT, STORIES, StudioError
from .cards import Image

HOME = pathlib.Path(os.getenv("CODEX_HOME", pathlib.Path.home() / ".codex"))
EMPTY = {}       # Codex folder -> when its workspace last said that its allowance is used up
REST = 20 * 60   # seconds before such a workspace is tried again
SAMPLES = ROOT / "data" / "mau"
ORDER = """Make exactly one image with your built-in image_gen tool, in one call. Run no shell command, write no file, do not draw with code.
Pass every attached file below in referenced_image_paths, in this order:
{paths}
Give the tool the whole BRIEF word for word as its prompt. Do not shorten it, soften it or add ideas. If the tool refuses, answer with its reason in one line. Otherwise answer only: done.

BRIEF
{brief}"""


# What a picture order never needs. Without these a call reads about 5,000 tokens of instructions instead of 20,000.
UNUSED = ("apps", "plugins", "browser_use", "browser_use_external", "in_app_browser", "computer_use", "skill_mcp_dependency_install",
          "tool_suggest", "goals", "hooks", "shell_tool", "unified_exec", "sleep_tool", "worktrees", "workspace_dependencies")


class Busy(StudioError):
    """The ChatGPT plan has no allowance left for now."""


def homes():
    """The signed-in Codex folders, the app's own first. Each folder holds the sign-in of one ChatGPT workspace."""
    others = [pathlib.Path(path).expanduser() for path in CONFIG["codex"].get("other_homes", [])]
    return [HOME, *(home for home in others if (home / "auth.json").is_file())]


def program():
    found = sorted(pathlib.Path(os.getenv("LOCALAPPDATA", "")).glob("OpenAI/Codex/bin/*/codex.exe"), key=lambda path: path.stat().st_mtime)
    path = str(found[-1]) if found else shutil.which("codex")
    if not path:
        raise StudioError("Không tìm thấy Codex trên máy. Cài ứng dụng Codex và đăng nhập ChatGPT")
    return path


def command(work, attached, video=False):
    """The Codex call for one picture, with nothing in it that drawing does not need. video: a moment of movement, which has its own model."""
    model, effort = (CONFIG["codex"][f"{'video_' if video else ''}{key}"] for key in ("model", "effort"))
    rules = json.dumps(str(ROOT / "data" / "codex-ve.md"))
    return [program(), "exec", "--ignore-user-config", "--skip-git-repo-check", "--json", "-s", "read-only", "--no-subagents",
            "-m", model,  # named here, because the user's own Codex settings are ignored
            "-c", 'approval_policy="never"', "-c", f'model_reasoning_effort="{effort}"',
            "-c", "project_doc_max_bytes=0",  # AGENTS.md is for the people and agents who work on the code
            "-c", f"model_instructions_file={rules}", *(part for name in UNUSED for part in ("--disable", name)),
            "-C", str(work), *(part for path in attached for part in ("-i", path)), "--", "-"]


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
    for path in (path for home in homes() for path in (home / "sessions").rglob(f"*{thread}*.jsonl")):
        found = re.findall(r'"secondary":\{"used_percent":([\d.]+)', path.read_text(encoding="utf-8", errors="replace"))
        if found:
            return float(found[-1])
    return None


def draw(brief, references, target, started=lambda thread: None, video=False):
    """Draw one picture; when a workspace has no allowance left, go on with the next one. Busy only when all are used up."""
    last = None
    for home in homes():
        if time.time() - EMPTY.get(home, -REST) < REST:
            continue
        try:
            return run_once(home, brief, references, target, started, video)
        except Busy as error:
            EMPTY[home], last = time.time(), error
    raise last or Busy("mọi không gian Codex đều đã hết lượt")


def run_once(home, brief, references, target, started, video):
    """Draw one picture into target, in the background: `codex exec` leaves no chat in the Codex app.

    Returns the share of the weekly allowance used.
    """
    paths = [str(pathlib.Path(path).resolve()) for path in references]
    order = ORDER.format(paths="\n".join(f"{number}. {path}" for number, path in enumerate(paths, 1)), brief=brief)
    work = STORIES / "codex"
    work.mkdir(parents=True, exist_ok=True)
    run = subprocess.Popen(command(work, paths, video), env={**os.environ, "CODEX_HOME": str(home)},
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
    raise (Busy if re.search(r"usage limit|rate limit|quota|too many requests|out of credits", reason, re.I) else StudioError)(reason)


def collect(thread, target):
    """Copy the newest picture of a Codex run into the story. False when it made none."""
    found = sorted((path for home in homes() for path in (home / "generated_images" / thread).glob("*.png")), key=lambda path: path.stat().st_mtime) if thread else []
    if not found:
        return False
    with Image.open(found[-1]) as image:
        if min(image.size) < 800:
            return False
        target.parent.mkdir(parents=True, exist_ok=True)
        image.convert("RGB").save(target)
    return True
