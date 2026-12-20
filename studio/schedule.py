"""Posting times: a fixed set of daily slots, one post per slot.

The old version learned the two best hours from the channel's own views. With five posts a day at
fixed hours there is nothing left to choose, and the views of each post are now judged in
`insight.py`, so only the slot list and the "next free times" remain.
"""
import datetime as dt

from .common import CONFIG, now, parse_time

RULES = CONFIG["schedule"]
FILM_HOUR = "19:00"  # the long film of the day
LEAD_MINUTES = 30     # the platforms refuse a time that is too close, and the upload itself takes a while


def youtube_time(moment):
    return (parse_time(moment) + dt.timedelta(minutes=RULES["youtube_after_minutes"])).isoformat()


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
            if moment > now() + dt.timedelta(minutes=LEAD_MINUTES) and moment.isoformat() not in taken:
                found.append(moment.isoformat())
        day += dt.timedelta(days=1)
    return found[:count]
