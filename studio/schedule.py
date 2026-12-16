"""Posting times: a fixed set of daily slots, one post per slot.

The old version learned the two best hours from the channel's own views. With five posts a day at
fixed hours there is nothing left to choose, and the views of each post are now judged in
`insight.py`, so only the slot list and the "next free times" remain.
"""
import datetime as dt

from .common import CONFIG, now

RULES = CONFIG["schedule"]


def run(own=()):
    """The posting hours, in the shape the review page and the analysis expect."""
    return {"chosen": RULES["daily_times"], "own_posts": len(own), "status": "giờ cố định mỗi ngày"}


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
