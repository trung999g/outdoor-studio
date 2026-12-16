"""The public report page: numbers of the channel's own posts, the plan and the progress, as one JSON file next to bao-cao.html.

The whole repository root is published, so only what is already public on the channels (title, status, views, scheduled hours)
and the plan is written here: no caption, no path, no token, no picture.
"""
import json
from pathlib import Path

from . import jobs, kehoach, ops, progress
from .common import STORIES, StudioError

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


URL = "https://seuechmkcchugdatufus.supabase.co"
KEY_FILE = STORIES / "nhat-ky" / "supabase-ghi.txt"  # the secret key lives here only; stories/nhat-ky is outside Git


def publish():
    """Export, then write the report into the one row of public.bao_cao on Supabase. The page reads that row with the public key."""
    import urllib.error
    import urllib.request
    data = export()
    if not KEY_FILE.is_file():
        raise StudioError(f"Chưa có khóa ghi Supabase: lưu khóa secret vào {KEY_FILE.relative_to(STORIES.parent)}")
    key = KEY_FILE.read_text(encoding="utf-8").strip()
    body = json.dumps({"id": 1, "data": data}, ensure_ascii=False).encode()
    request = urllib.request.Request(f"{URL}/rest/v1/bao_cao?on_conflict=id", body, method="POST", headers={
        "apikey": key, "Authorization": f"Bearer {key}", "Content-Type": "application/json; charset=utf-8",
        "Prefer": "resolution=merge-duplicates,return=minimal"})
    try:
        urllib.request.urlopen(request, timeout=30).close()
    except urllib.error.HTTPError as error:
        raise StudioError(f"Supabase từ chối ({error.code}): bảng bao_cao chưa tạo hoặc khóa sai") from None
    except OSError as error:
        raise StudioError(f"Không nối được Supabase: {error}") from None
    return {"ghi": "supabase", "bai": len(data["posts"])}
