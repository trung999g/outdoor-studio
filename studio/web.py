"""The public report page: numbers of the channel's own posts, the plan and the progress, as one JSON file next to bao-cao.html.

The whole repository root is published, so only what is already public on the channels (title, status, views, scheduled hours)
and the plan is written here: no caption, no path, no token, no picture.
"""
import datetime as dt
import json
import re
import statistics
from pathlib import Path

from . import codex, insight, jobs, kehoach, ops, progress
from .common import STORIES, StudioError, now, parse_time

TARGET = Path(__file__).resolve().parent.parent / "bao-cao.json"
STATES = {"da-dang": "Đã đăng", "da-hen": "Đã hẹn giờ", "da-duyet": "Đã duyệt", "cho-duyet": "Chờ duyệt", "dang-lam": "Đang làm"}


PLATFORMS = ("tiktok", "youtube")
STORY_SHARE = 14.0   # share of the weekly Codex allowance one story of 3-4 posts used on 16/12/2026 (one day of data: low confidence)


def capacity():
    """Codex allowance as Codex last reported it in its own session logs (read only)."""
    files = sorted((codex.HOME / "sessions").rglob("*.jsonl"), key=lambda path: path.stat().st_mtime)[-6:]
    for path in reversed(files):
        found = re.findall(r'"primary":\{"used_percent":([\d.]+),"window_minutes":300,"resets_at":(\d+)\},"secondary":\{"used_percent":([\d.]+),"window_minutes":10080,"resets_at":(\d+)',
                           path.read_text(encoding="utf-8", errors="replace"))
        if found:
            five, five_reset, week, week_reset = found[-1]
            stop = 80.0
            return {"five_hour_used": float(five), "five_hour_resets": dt.datetime.fromtimestamp(int(five_reset), now().tzinfo).isoformat(),
                    "week_used": float(week), "week_resets": dt.datetime.fromtimestamp(int(week_reset), now().tzinfo).isoformat(),
                    "stories_left_to_stop": max(0, int((stop - float(week)) // STORY_SHARE)),
                    "stories_left_to_full": max(0, int((100 - float(week)) // STORY_SHARE)),
                    "confidence": "thấp: mới có một ngày dữ liệu về mức tiêu hao mỗi truyện"}
    return {}


def charts(posts):
    """Numbers behind the report's charts: per-post views, TikTok against YouTube, the next seven days and a forecast."""
    followers = kehoach.followers()
    rows = []
    for row in insight.posted_posts():
        shots = row["post"].get("stats", {})
        rows.append({"label": f"{row['name']} · Tập {row['index']}",
                     **{platform: (shots.get(platform) or [{}])[-1].get("views") for platform in PLATFORMS}})
    compare = {}
    for platform in PLATFORMS:
        seen = [row[platform] for row in rows if row[platform] is not None]
        compare[platform] = {"posted": sum(1 for p in posts if p["status"] == "Đã đăng"), "measured": len(seen), "views": sum(seen),
                             "average": round(sum(seen) / len(seen)) if seen else None, "median": round(statistics.median(seen)) if seen else None,
                             "best": max(seen) if seen else None, "followers": followers.get(platform),
                             "scheduled": sum(1 for p in posts if platform in p["scheduled"])}
    today = now().date()
    days = [(today + dt.timedelta(days=offset)) for offset in range(7)]
    by_day = {day.isoformat(): {"tiktok": 0, "youtube": 0} for day in days}
    for post in posts:
        for platform, when in post["scheduled"].items():
            key = parse_time(when).date().isoformat()
            if key in by_day:
                by_day[key][platform] += 1
    forecast = {}
    for platform in PLATFORMS:
        seen = [row[platform] for row in rows if row[platform] is not None]
        coming = sum(day[platform] for day in by_day.values())
        if seen:
            middle = statistics.median(seen)
            low, high = (min(seen), max(seen)) if len(seen) > 1 else (middle * 0.5, middle * 1.5)
        else:
            middle = low = high = None
        forecast[platform] = {"coming_posts": coming, "per_post": None if middle is None else round(middle),
                              "low": None if low is None else round(coming * low), "mid": None if middle is None else round(coming * middle),
                              "high": None if high is None else round(coming * high), "based_on": len(seen)}
    return {"views": rows, "compare": compare, "schedule": [{"day": key, **value} for key, value in by_day.items()],
            "forecast": {"views": forecast, "capacity": capacity(),
                         "caution": "Dự báo chỉ nhân số bài đã hẹn giờ với lượt xem đã đo của các bài trước (trung vị, khoảng thấp-cao). "
                                    "Với ít hơn 10 bài đã đo, độ tin cậy thấp và có thể lệch nhiều lần."}}


def export():
    """Write bao-cao.json and return what was written."""
    overview = jobs.overview()
    posts = [{"name": p["name"], "index": p["index"], "arc": p["arc"], "status": STATES.get(p["status"], p["status"]),
              "posted_at": p.get("posted_at"), "scheduled": p.get("scheduled") or {}, "views": p.get("views")}
             for p in overview["posts"]]
    analysis = overview.get("insight") or {}
    data = {"updated": overview["status"].get("at"), "note": overview["status"].get("text"), "plan": kehoach.status(), "ops": ops.summary(),
            "progress": progress.latest()[:20], "posts": posts,
            "insight": {"at": analysis.get("at"), "caution": analysis.get("caution"),
                        "items": [{k: i.get(k) for k in ("name", "index", "platform", "views", "age_hours", "verdict_text", "ratio", "causes")}
                                  for i in analysis.get("items", [])],
                        "suggestions": analysis.get("suggestions", [])},
            "charts": charts(posts)}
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
