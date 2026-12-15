"""Choose posting slots from what the channel's own posts show.

Every candidate slot gets a score: how far posts published near that time sit above or below the
usual views, pulled towards zero when there are few of them. Reference-channel posts count for
less and are compared only with each other. Until the channel has enough posts, the second slot
goes to the least-tested time, because a slot that is never tried can never be measured.
"""
import datetime as dt
import math
import statistics

from .common import CONFIG, StudioError, now, parse_time
from .research import reference_posts

RULES = CONFIG["schedule"]
SPREAD_HOURS = 1.0      # a post counts fully at its own hour and fades within about two hours
PRIOR_POSTS = 3.0       # strength of the pull towards "no difference"
REFERENCE_WEIGHT = 0.25


def hours(clock):
    hour, minute = clock.split(":")
    return int(hour) + int(minute) / 60


def distance(a, b):
    gap = abs(a - b) % 24
    return min(gap, 24 - gap)


def normalise(posts, weight):
    """Express views as a log ratio to the group's median, so one viral post does not decide everything."""
    if not posts:
        return []
    middle = statistics.median(math.log1p(post["views"]) for post in posts)
    rows = []
    for post in posts:
        local = parse_time(post["published_at"])
        lift = max(-2.0, min(2.0, math.log1p(post["views"]) - middle))
        rows.append((local.hour + local.minute / 60, lift, weight))
    return rows


def analyse(own, reference=()):
    evidence = normalise(own, 1.0) + normalise(reference, REFERENCE_WEIGHT)
    slots = []
    for clock in RULES["candidates"]:
        near = [(weight * math.exp(-distance(hours(clock), hour) ** 2 / (2 * SPREAD_HOURS ** 2)), lift)
                for hour, lift, weight in evidence]
        amount = sum(weight for weight, _ in near)
        score = sum(weight * lift for weight, lift in near) / (amount + PRIOR_POSTS)
        tested = sum(distance(hours(clock), hour) <= 1 for hour, _, weight in evidence if weight == 1.0)
        slots.append({"time": clock, "score": round(score, 3), "evidence": round(amount, 2), "own_posts": tested})
    best = max(slots, key=lambda slot: slot["score"])  # with no data, the config order decides
    others = [slot for slot in slots if distance(hours(slot["time"]), hours(best["time"])) >= RULES["min_gap_hours"]]
    if not others:
        raise StudioError("schedule.candidates cần ít nhất hai giờ cách nhau đủ min_gap_hours")
    learning = len(own) < RULES["min_own_posts"]
    second = min(others, key=lambda slot: slot["evidence"]) if learning else max(others, key=lambda slot: slot["score"])
    chosen = RULES.get("daily_times") or sorted([best["time"], second["time"]])  # fixed daily times win when set
    return {"slots": slots, "chosen": chosen, "own_posts": len(own),
            "status": "đang thử nghiệm" if learning else "dựa trên dữ liệu kênh",
            "analysed_at": now().isoformat()}


def next_slots(chosen, count, taken=()):
    """The next free posting times, one post per slot."""
    day, found = now(), []
    while len(found) < count:
        for clock in chosen:
            hour, minute = map(int, clock.split(":"))
            moment = day.replace(hour=hour, minute=minute, second=0)
            if moment > now() and moment.isoformat() not in taken:
                found.append(moment.isoformat())
        day += dt.timedelta(days=1)
    return found[:count]


def run(own=()):
    reference = [{"published_at": post["created_at"], "views": post["views"]}
                 for post in reference_posts() if not post.get("pinned")]
    return analyse(list(own), reference)
