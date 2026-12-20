"""Shared configuration and JSON helpers."""
import contextlib
import datetime as dt
import json
import os
import pathlib
import threading
import time
import zoneinfo

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "studio.config.json").read_text(encoding="utf-8"))
STORIES = pathlib.Path(os.getenv("STUDIO_STORIES_DIR", str(ROOT / "stories"))).resolve()


class StudioError(RuntimeError):
    """An expected problem. Shown without a traceback."""


def log(message):
    try:
        print(message, flush=True)
    except UnicodeEncodeError:  # an old Windows console
        print(ascii(message), flush=True)


def now():
    return dt.datetime.now(zoneinfo.ZoneInfo(CONFIG["timezone"])).replace(microsecond=0)


def parse_time(value):
    parsed = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    return parsed.astimezone(zoneinfo.ZoneInfo(CONFIG["timezone"]))


def read_json(path, default=None):
    path = pathlib.Path(path)
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def write_json(path, value):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(f"{path.suffix}.{os.getpid()}-{threading.get_ident()}.tmp")  # its own: drawing and building may write the same file at once
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for attempt in range(40):  # Windows refuses to replace a file while another program is reading it
        try:
            return temporary.replace(path)
        except PermissionError:
            if attempt == 39:
                raise
            time.sleep(0.05)


@contextlib.contextmanager
def edit_json(path):
    """Change a JSON file safely while the review page and Claude may both be writing it."""
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    lock, deadline = path.with_suffix(".lock"), time.time() + 10
    while True:
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
            break
        except (FileExistsError, PermissionError):
            if lock.exists() and time.time() - lock.stat().st_mtime > 60:
                lock.unlink(missing_ok=True)  # left behind by a killed process
            elif time.time() > deadline:
                raise StudioError(f"{path.name} đang được ghi ở nơi khác; thử lại sau") from None
            time.sleep(0.05)
    try:
        value = read_json(path, {})
        yield value
        write_json(path, value)
    finally:
        lock.unlink(missing_ok=True)
