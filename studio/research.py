"""Find and rank niches from free public signals.

Signals: YouTube search suggestions, hand-logged reference posts and, when YOUTUBE_API_KEY is
set, views per day of recent YouTube videos. News search was dropped: it returned unrelated stories.
"""
import datetime as dt
import math
import os
import statistics

import requests

from .common import CONFIG, ROOT, StudioError, log, now, parse_time, read_json, write_json

OUT = ROOT / "data" / "research.json"
# Signals with no data at all are dropped and the remaining weights rescaled.
WEIGHTS = {"youtube": 0.6, "reference": 0.25, "suggest": 0.15}


def reference_posts():
    return (read_json(ROOT / "data" / "reference_posts.json") or {}).get("posts", [])


def _get(url, params):
    response = requests.get(url, params=params, timeout=20, headers={"User-Agent": "OutdoorStudio/2.0"})
    response.raise_for_status()
    return response


def suggestions(seed):
    data = _get("https://suggestqueries.google.com/complete/search",
                {"client": "firefox", "ds": "yt", "hl": "vi", "gl": "VN", "q": seed}).json()
    return [text for text in data[1] if text != seed][:10]


def youtube(seed, key):
    base = "https://www.googleapis.com/youtube/v3/"
    start = (now().astimezone(dt.timezone.utc) - dt.timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    found = _get(base + "search", {"part": "id", "q": seed, "type": "video", "order": "viewCount",
                                   "publishedAfter": start, "relevanceLanguage": "vi", "regionCode": "VN",
                                   "maxResults": 25, "key": key}).json()
    ids = [item["id"]["videoId"] for item in found.get("items", [])]
    if not ids:
        return []
    rows = _get(base + "videos", {"part": "snippet,statistics", "id": ",".join(ids), "key": key}).json()
    videos = []
    for row in rows.get("items", []):
        days = max(1, (now() - parse_time(row["snippet"]["publishedAt"])).total_seconds() / 86400)
        videos.append({"title": row["snippet"]["title"][:200], "url": "https://youtu.be/" + row["id"],
                       "views_per_day": round(int(row["statistics"].get("viewCount", 0)) / days)})
    return sorted(videos, key=lambda video: -video["views_per_day"])


def reference_signal(niche_id, posts):
    """Median views of unpinned reference posts. Pinned posts get extra traffic, so skip them."""
    views = [post["views"] for post in posts if post.get("niche") == niche_id and not post.get("pinned")]
    return (statistics.median(views), len(views)) if views else (0, 0)


def rank(rows):
    """Scale each signal against the best niche, then combine with the configured weights.

    A niche with no data for a signal gets the middle value of the others, not zero. Zero would
    mean "nobody watches this", and a new niche would never be tried.
    """
    active = {key: weight for key, weight in WEIGHTS.items() if any(row["signals"][key] for row in rows)}
    total = sum(active.values()) or 1
    for row in rows:
        row["score"] = 0
    for key, weight in active.items():
        best = max(math.log1p(row["signals"][key]) for row in rows)
        scaled = [math.log1p(row["signals"][key]) / best for row in rows if row["signals"][key]]
        for row in rows:
            part = math.log1p(row["signals"][key]) / best if row["signals"][key] else statistics.median(scaled)
            row["score"] += 100 * weight * part / total
    for row in rows:
        row["score"] = round(row["score"], 1)
        row["confidence"] = "khá" if row["signals"]["youtube"] else "thấp"
    return sorted(rows, key=lambda row: -row["score"])


def run():
    key = os.getenv("YOUTUBE_API_KEY", "").strip()
    posts = reference_posts()
    rows, errors = [], []
    for niche in CONFIG["research"]["niches"]:
        ideas, videos = [], []
        for seed in niche["seeds"]:
            jobs = [(suggestions, ideas, (seed,))]
            if key:
                jobs.append((youtube, videos, (seed, key)))
            for function, target, args in jobs:
                try:
                    target.extend(function(*args))
                except (requests.RequestException, ValueError, KeyError) as exc:
                    # Log the type only: request exceptions contain the URL, which holds the API key.
                    errors.append(f"{function.__name__}/{seed}: {type(exc).__name__}")
        median, count = reference_signal(niche["id"], posts)
        views = [video["views_per_day"] for video in videos]
        rows.append({"id": niche["id"], "label": niche["label"], "reference_posts": count,
                     "signals": {"youtube": statistics.median(views) if views else 0, "reference": median,
                                 "suggest": len(set(ideas))},
                     "ideas": list(dict.fromkeys(ideas))[:12], "videos": videos[:5]})
    if not any(row["ideas"] or row["videos"] for row in rows):
        raise StudioError("Không lấy được tín hiệu nào; giữ kết quả lần trước. " + "; ".join(errors))
    result = {"collected_at": now().isoformat(), "niches": rank(rows), "errors": errors,
              "limitations": "Điểm so sánh tương đối giữa các ngách trong cấu hình. Khi chưa có "
                             "YOUTUBE_API_KEY, hệ thống chưa đo được lượt xem nên độ tin cậy thấp."}
    write_json(OUT, result)
    for row in result["niches"]:
        log(f"{row['score']:>5}  {row['label']}  (tin cậy {row['confidence']})")
    return result


def best_niche(recent=()):
    """Highest score, minus a penalty for each recent episode in the same niche so topics rotate."""
    snapshot = read_json(OUT)
    if not snapshot or (now() - parse_time(snapshot["collected_at"])).days >= 7:
        snapshot = run()
    return max(snapshot["niches"], key=lambda niche: niche["score"] - 10 * list(recent).count(niche["label"]))
