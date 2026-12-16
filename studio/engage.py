"""Reacting to comments on the channel's own posts.

Claude does the clicking in TikTok Studio and YouTube Studio (Chrome); this module only remembers which
comments were already reacted to, so each run does new ones only, and counts them. A reaction is a like
(TikTok) or a heart and like (YouTube). The studio never replies to, pins, hides, reports or deletes comments.
"""
import hashlib

from .common import CONFIG, STORIES, StudioError, now, parse_time, read_json, write_json

FILE = STORIES / "tuong-tac" / "da-tha.json"
PLATFORMS = ("tiktok", "youtube")
LIMITS = CONFIG.get("engage", {"per_run": 40, "per_day": 150})


def key(author, text):
    """A comment has no visible id in the studio pages, so identify it by who wrote what."""
    return hashlib.sha1(f"{author.strip().lower()}|{' '.join(text.split()).lower()}".encode()).hexdigest()[:16]


def seen(platform):
    return set((read_json(FILE) or {}).get(platform, {}))


def today(data=None):
    data = data if data is not None else read_json(FILE) or {}
    day = now().date().isoformat()
    return sum(1 for rows in data.values() for at in rows.values() if at.startswith(day))


def budget():
    """How many more reactions this run may do."""
    return max(0, min(LIMITS["per_run"], LIMITS["per_day"] - today()))


def record(platform, keys):
    """Remember reacted comments; ignores ones already recorded."""
    if platform not in PLATFORMS:
        raise StudioError("Nền tảng phải là tiktok hoặc youtube")
    data = read_json(FILE) or {}
    rows = data.setdefault(platform, {})
    added = [item for item in keys if item not in rows]
    for item in added:
        rows[item] = now().isoformat()
    write_json(FILE, data)
    return {"added": len(added), "today": today(data), "budget": budget()}


def summary():
    data = read_json(FILE) or {}
    return {"total": {platform: len(rows) for platform, rows in data.items()}, "today": today(data), "budget": budget(),
            "last": max([at for rows in data.values() for at in rows.values()] or [None])}
