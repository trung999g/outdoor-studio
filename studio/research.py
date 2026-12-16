"""Find and rank niches from free public signals and from the channel's own results.

Signals: how well the channel's own posted stories did in each niche (the strongest, once it exists),
hand-logged reference posts, and YouTube search suggestions. The YouTube video-views signal was
dropped: it needed an API key nobody set, so it never carried data. News search was dropped
earlier because it returned unrelated stories.
"""
import math
import statistics

import requests

from .common import CONFIG, ROOT, STORIES, StudioError, log, now, parse_time, read_json, write_json

OUT = ROOT / "data" / "research.json"
# Signals with no data at all are dropped and the remaining weights rescaled.
WEIGHTS = {"own": 0.5, "reference": 0.3, "suggest": 0.2}
UNTESTED = {"own": 0.5}   # a niche the channel never tried scores half of the typical tried one, so proven niches lead and new ones are still tried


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


def reference_signal(niche_id, posts):
    """Median views of unpinned reference posts. Pinned posts get extra traffic, so skip them."""
    views = [post["views"] for post in posts if post.get("niche") == niche_id and not post.get("pinned")]
    return (statistics.median(views), len(views)) if views else (0, 0)


def own_signal():
    """Median of the best latest view count of each posted story's episodes, per niche label.

    Views come from `python -m studio stats` (or the owner typing them in); a post without numbers adds nothing.
    """
    per_niche = {}
    for path in sorted(STORIES.glob("*/state.json")):
        made = read_json(STORIES / f"{path.parent.name}.json") or {}
        for post in (read_json(path) or {}).get("posts", {}).values():
            if post.get("status") != "da-dang":
                continue
            counts = [shots[-1]["views"] for shots in post.get("stats", {}).values() if shots]
            counts += [post["views"]] if post.get("views") is not None else []
            if counts and made.get("niche"):
                per_niche.setdefault(made["niche"], []).append(max(counts))
    return {label: statistics.median(views) for label, views in per_niche.items()}


def rank(rows):
    """Scale each signal against the best niche, then combine with the configured weights.

    A niche with no data for a signal gets the middle value of the others, not zero. Zero would
    mean "nobody watches this", and a new niche would never be tried.
    """
    value = lambda row, key: row["signals"].get(key, 0)
    active = {key: weight for key, weight in WEIGHTS.items() if any(value(row, key) for row in rows)}
    total = sum(active.values()) or 1
    for row in rows:
        row["score"] = 0
    for key, weight in active.items():
        best = max(math.log1p(value(row, key)) for row in rows)
        scaled = [math.log1p(value(row, key)) / best for row in rows if value(row, key)]
        for row in rows:
            part = math.log1p(value(row, key)) / best if value(row, key) else UNTESTED.get(key, 1.0) * statistics.median(scaled)
            row["score"] += 100 * weight * part / total
    for row in rows:
        row["score"] = round(row["score"], 1)
        row["confidence"] = "khá" if value(row, "own") else "thấp"
    return sorted(rows, key=lambda row: -row["score"])


def run():
    posts, own = reference_posts(), own_signal()
    rows, errors = [], []
    for niche in CONFIG["research"]["niches"]:
        ideas = []
        for seed in niche["seeds"]:
            try:
                ideas.extend(suggestions(seed))
            except (requests.RequestException, ValueError, KeyError) as exc:
                errors.append(f"suggestions/{seed}: {type(exc).__name__}")
        median, count = reference_signal(niche["id"], posts)
        rows.append({"id": niche["id"], "label": niche["label"], "reference_posts": count,
                     "signals": {"own": own.get(niche["label"], 0), "reference": median, "suggest": len(set(ideas))},
                     "ideas": list(dict.fromkeys(ideas))[:12]})
    if not any(row["ideas"] for row in rows):
        raise StudioError("Không lấy được tín hiệu nào; giữ kết quả lần trước. " + "; ".join(errors))
    result = {"collected_at": now().isoformat(), "niches": rank(rows), "errors": errors,
              "limitations": "Điểm so sánh tương đối giữa các ngách trong cấu hình. Số liệu của chính kênh "
                             "(python -m studio stats) càng nhiều thì độ tin cậy càng cao."}
    write_json(OUT, result)
    for row in result["niches"]:
        log(f"{row['score']:>5}  {row['label']}  (tin cậy {row['confidence']})")
    return result


def best_niche(recent=()):
    """Highest score, minus a penalty for each recent episode in the same niche so topics rotate.

    The channel's own results are read fresh each time, so a niche that just did well moves up at once.
    """
    snapshot = read_json(OUT)
    if not snapshot or (now() - parse_time(snapshot["collected_at"])).days >= 7:
        snapshot = run()
    own = own_signal()
    for row in snapshot["niches"]:
        row["signals"]["own"] = own.get(row["label"], 0)
    from . import kehoach   # the plan decides which niches are open right now
    open_labels = kehoach.allowed()
    niches = [niche for niche in rank(snapshot["niches"]) if niche["label"] in open_labels] or rank(snapshot["niches"])
    return max(niches, key=lambda niche: niche["score"] - 10 * list(recent).count(niche["label"]))
