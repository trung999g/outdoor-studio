"""Tell the owner when a chapter has moved on a step, so nobody has to open each folder to find out.

`update` compares every story with what it saw last time and adds one line per milestone to
`stories/tien-do/nhat-ky.json`: designs locked, a post passing 25, 50, 75 and 100 percent of its pictures,
and each change of a post's status (assembled, ready, scheduled, posted). The review page shows
the latest lines. `news` hands the lines nobody has announced yet to Claude, who sends them to the
owner's phone in one short message. It never carries a picture or a file.
"""
from . import jobs, story
from .common import STORIES, StudioError, now, read_json, write_json

LOG = STORIES / "tien-do" / "nhat-ky.json"
STEPS = (25, 50, 75, 100)
STATUS = {"kiem-cuoi": "đã ghép slide và video, đang kiểm cuối", "cho-duyet": "đã qua kiểm cuối",
          "da-duyet": "đã được duyệt", "da-hen": "đã hẹn giờ đăng", "da-dang": "đã đăng"}


def update():
    log = read_json(LOG) or {"seen": None, "events": []}
    first, seen, found = log["seen"] is None, dict(log["seen"] or {}), []
    for name in jobs.names():
        try:
            made, data = story.load(name), jobs.state(name)
        except StudioError:
            continue
        label = made["name"]
        if data.get("locked") and seen.get(f"{name}/khoa") != "da-khoa":
            seen[f"{name}/khoa"] = "da-khoa"
            found.append(f"{label}: nhân vật và bối cảnh đã khóa, bắt đầu vẽ các cảnh")
        for index in range(1, len(made["posts"]) + 1):
            files = jobs.post_files(made, index)
            percent = 100 * sum(jobs.passed(data, file) for file in files) // len(files)
            reached = max([step for step in STEPS if percent >= step], default=0)
            if reached > seen.get(f"{name}/{index}/anh", 0):
                seen[f"{name}/{index}/anh"] = reached
                found.append(f"{label} · Bài {index}: đã soát đạt {reached}% ảnh")
            status = data.get("posts", {}).get(str(index), {}).get("status")
            if status in STATUS and seen.get(f"{name}/{index}/trang-thai") != status:
                seen[f"{name}/{index}/trang-thai"] = status
                found.append(f"{label} · Bài {index}: {STATUS[status]}")
    if first:   # the first run only learns where things stand; it announces nothing old
        found = []
    log["seen"] = seen
    log["events"] = (log["events"] + [{"at": now().isoformat(), "text": text, "pushed": False} for text in found])[-60:]
    write_json(LOG, log)
    return found


def news():
    """The lines not yet sent to the owner's phone; each is handed out once."""
    update()
    log = read_json(LOG)
    fresh = [event for event in log["events"] if not event["pushed"]]
    for event in fresh:
        event["pushed"] = True
    write_json(LOG, log)
    return {"news": [event["text"] for event in fresh]}


def latest(count=12):
    return list(reversed((read_json(LOG) or {"events": []})["events"][-count:]))
