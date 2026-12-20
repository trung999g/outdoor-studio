"""Running the studio safely: one run at a time, a log of what happened, and a tidy disk.

`begin` and `end` guard the shared `build` folders against two runs at once. `note` writes one line per
event to `stories/nhat-ky/chay.jsonl`, and `summary` counts them, so the redo and warning rate can be seen.
`clean` removes what a posted episode no longer needs.
"""
import json
import shutil

from .common import StudioError, STORIES, now, parse_time, read_json, write_json

LOG = STORIES / "nhat-ky" / "chay.jsonl"
LOCK = STORIES / "nhat-ky" / "dang-chay.json"
POSTING = LOCK.with_name("dang-hen.json")  # uploading works beside the main run, but two uploads at once would post twice
STALE_MINUTES = 180   # a run that never called `end` stops blocking after this long
KEEP_VIDEO_DAYS = 7   # videos of posted episodes are kept this long, in case the owner wants them again


def begin(label="chạy", lock=None):
    lock = lock or LOCK
    current = read_json(lock)
    if current and (now() - parse_time(current["at"])).total_seconds() < STALE_MINUTES * 60:
        raise StudioError(f"Đang có lượt chạy khác ({current['label']}, từ {parse_time(current['at']):%H:%M}); không chạy chen")
    write_json(lock, {"label": label, "at": now().isoformat()})
    note("bat-dau", label)


def end(lock=None):
    lock = lock or LOCK
    note("ket-thuc", (read_json(lock) or {}).get("label", ""))
    lock.unlink(missing_ok=True)


def note(kind, text=""):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({"at": now().isoformat(), "kind": kind, "text": str(text)[:300]}, ensure_ascii=False) + "\n")


def summary(days=7):
    """Count the events of the last days, by kind and by day."""
    events = [json.loads(line) for line in LOG.read_text(encoding="utf-8").splitlines() if line.strip()] if LOG.exists() else []
    recent = [event for event in events if (now() - parse_time(event["at"])).days < days]
    total, per_day = {}, {}
    for event in recent:
        total[event["kind"]] = total.get(event["kind"], 0) + 1
        day = per_day.setdefault(parse_time(event["at"]).strftime("%d/%m"), {})
        day[event["kind"]] = day.get(event["kind"], 0) + 1
    drawn = total.get("ve", 0)
    return {"days": days, "total": total, "per_day": per_day,
            "redo_rate": round(total.get("redo", 0) / drawn, 2) if drawn else None}


def clean():
    """Free disk space: old picture versions, build leftovers, inspection sheets, and the videos of old posted episodes."""
    freed, removed = 0, []

    def drop(path):
        nonlocal freed
        size = sum(item.stat().st_size for item in path.rglob("*") if item.is_file()) if path.is_dir() else path.stat().st_size
        shutil.rmtree(path) if path.is_dir() else path.unlink()
        freed += size
        removed.append(str(path.relative_to(STORIES)))

    for state in sorted(STORIES.glob("*/state.json")):
        folder, data = state.parent, read_json(state) or {}
        for path in (folder / "images" / "cu", folder / "build"):
            if path.exists() and not (path.name == "build" and any(path.iterdir())):   # a non-empty build may be in use
                drop(path)
        for path in (*folder.glob("soat*.jpg"), *folder.glob("doi-*.jpg")):
            drop(path)
        for index, post in data.get("posts", {}).items():
            if post.get("status") == "da-dang" and post.get("posted_at") and \
                    (now() - parse_time(post["posted_at"])).days >= KEEP_VIDEO_DAYS:
                for name in ("video.mp4", "short.mp4"):
                    path = folder / f"bai-{index}" / name
                    if path.exists():
                        drop(path)
    note("don-dep", f"{len(removed)} mục, {freed / 1e6:.0f} MB")
    return {"freed_mb": round(freed / 1e6), "removed": removed}
