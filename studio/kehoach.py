"""The channel plan: which phase we are in, what the rules of that phase are, and whether the goals are met.

The phases and goals live in `studio.config.json` under `plan`. The studio follows them in two places:
`research.best_niche` only offers the niches the current phase allows, and the hourly run reads `python -m studio ke-hoach`
before it does anything else. Numbers come from the channel's own posts (`python -m studio stats`) and
the follower counts typed in with `python -m studio theo-doi`.
"""
import datetime as dt
import json
import statistics

from .common import CONFIG, STORIES, StudioError, now, read_json, write_json

PLAN = CONFIG["plan"]
FOLLOWERS = STORIES / "ke-hoach" / "theo-doi.json"
PLATFORMS = ("tiktok", "youtube")


def day():
    return (now().date() - dt.date.fromisoformat(PLAN["start"])).days + 1


def phase():
    today = day()
    for item in PLAN["phases"]:
        if item["from_day"] <= today <= item["to_day"]:
            return item
    return PLAN["phases"][-1] if today > PLAN["phases"][-1]["to_day"] else PLAN["phases"][0]


def niches():
    """Per niche label: stories made, posts made, posts posted and the views of those."""
    found = {niche["label"]: {"stories": 0, "posts": 0, "posted": 0, "views": []} for niche in CONFIG["research"]["niches"]}
    for path in sorted(STORIES.glob("*/state.json")):
        made = read_json(STORIES / f"{path.parent.name}.json") or {}
        row = found.get(made.get("niche"))
        if not row:
            continue
        row["stories"] += 1
        row["posts"] += len(made.get("posts", []))
        for post in (read_json(path) or {}).get("posts", {}).values():
            if post.get("status") != "da-dang":
                continue
            row["posted"] += 1
            counts = [shots[-1]["views"] for shots in post.get("stats", {}).values() if shots]
            counts += [post["views"]] if post.get("views") is not None else []
            if counts:
                row["views"].append(max(counts))
    return found


def allowed():
    """Niche labels the current phase lets the studio write next."""
    rows, rules = niches(), phase()
    if rules["mode"] == "explore":
        short = {label: row["stories"] for label, row in rows.items() if row["stories"] < rules["min_stories_per_niche"]}
        fewest = min(short.values(), default=None)   # the least explored niches go first
        return [label for label, count in short.items() if count == fewest] or list(rows)
    seen = {label: statistics.median(row["views"]) for label, row in rows.items() if len(row["views"]) >= rules["weak_after_posts"]}
    if not seen:
        return list(rows)
    middle = statistics.median(seen.values())
    weak = {label for label, views in seen.items() if views < rules["weak_below"] * middle}
    return [label for label in rows if label not in weak] or list(rows)


def record_followers(platform, count):
    if platform not in PLATFORMS:
        raise StudioError("Nền tảng phải là tiktok hoặc youtube")
    data = read_json(FOLLOWERS) or {}
    data.setdefault(platform, []).append({"at": now().isoformat(), "count": int(count)})
    write_json(FOLLOWERS, data)
    return {"platform": platform, "count": int(count)}


def followers():
    data = read_json(FOLLOWERS) or {}
    return {platform: data[platform][-1]["count"] for platform in data if data[platform]}


def status():
    rules, rows = phase(), niches()
    posted = sum(row["posted"] for row in rows.values())
    measured = sum(len(row["views"]) for row in rows.values())
    gates = {}
    for key, need in rules.get("gates", {}).items():
        have = {"posts_posted": posted, "posts_measured": measured, "followers_total": sum(followers().values())}[key]
        gates[key] = {"need": need, "have": have, "ok": have >= need}
    return {"day": day(), "phase": rules["name"], "mode": rules["mode"], "rules": rules["rules"],
            "allowed_niches": allowed(),
            "niches": {label: {"stories": row["stories"], "posted": row["posted"],
                               "median_views": statistics.median(row["views"]) if row["views"] else None}
                       for label, row in rows.items()},
            "followers": followers(), "gates": gates,
            "decisions": [{**item, "days_left": (dt.date.fromisoformat(item["decide_on"]) - now().date()).days} for item in PLAN.get("decisions", [])],
            "ready_for_next": bool(gates) and all(item["ok"] for item in gates.values())}
