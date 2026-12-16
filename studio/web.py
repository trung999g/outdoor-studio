"""The public report page: numbers of the channel's own posts, the plan and the progress, as one JSON file next to bao-cao.html.

The whole repository root is published, so only what is already public on the channels (title, status, views, scheduled hours)
and the plan is written here: no caption, no path, no token, no picture.
"""
import json
from pathlib import Path

from . import jobs, kehoach, ops, progress
from .common import STORIES

TARGET = Path(__file__).resolve().parent.parent / "bao-cao.json"
STATES = {"da-dang": "Đã đăng", "da-hen": "Đã hẹn giờ", "da-duyet": "Đã duyệt", "cho-duyet": "Chờ duyệt", "dang-lam": "Đang làm"}


def export():
    """Write bao-cao.json and return what was written."""
    overview = jobs.overview()
    posts = [{"name": p["name"], "index": p["index"], "arc": p["arc"], "status": STATES.get(p["status"], p["status"]),
              "posted_at": p.get("posted_at"), "scheduled": p.get("scheduled") or {}, "views": p.get("views")}
             for p in overview["posts"]]
    insight = overview.get("insight") or {}
    data = {"updated": overview["status"].get("at"), "note": overview["status"].get("text"), "plan": kehoach.status(), "ops": ops.summary(),
            "progress": progress.latest()[:20], "posts": posts,
            "insight": {"at": insight.get("at"), "caution": insight.get("caution"),
                        "items": [{k: i.get(k) for k in ("name", "index", "platform", "views", "age_hours", "verdict_text", "ratio", "causes")}
                                  for i in insight.get("items", [])],
                        "suggestions": insight.get("suggestions", [])}}
    TARGET.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return data
