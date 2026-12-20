"""The work queue. Codex draws in the background while Claude inspects what is already drawn.

`draw` runs Codex side by side until nothing is left to draw. `next` gives Claude the next thing to
write or inspect. No picture reaches the owner before Claude has passed it, and no scene is drawn
before the designs of every character and place are approved and locked.
"""
import concurrent.futures as futures
import datetime as dt
import os
import re
import shutil
import threading
import time

from . import cards, codex, ops, phim, research, schedule, story, voice
from .common import CONFIG, STORIES, StudioError, edit_json, log, now, parse_time, read_json, write_json

LIMITS, CODEX = CONFIG["limits"], CONFIG["codex"]
STATUS = STORIES / "tinh-trang.json"
DRAWER = STORIES / "dang-ve.json"
LOOK_AT = 6  # pictures per inspection, so each one is large enough to judge
MAKING = threading.Lock()


# --- State ------------------------------------------------------------------

def state_path(name):
    return STORIES / name / "state.json"


def state(name):
    return {"files": {}, "posts": {}, **read_json(state_path(name), {})}


def entry(data, file):
    return data.setdefault("files", {}).setdefault(file, {})


def names():
    """Stories in the order they were written, but viewers waiting for the next episode of a story come first."""
    found = [path.stem for path in STORIES.glob("*.json") if path not in (STATUS, DRAWER)]

    def order(name):
        data = state(name)
        shown = [post.get("status") for post in data["posts"].values()]
        waited_for = any(status in ("da-hen", "da-dang") for status in shown) and len(shown) < len((read_json(STORIES / f"{name}.json") or {}).get("posts", []))
        return not waited_for, data.get("started", "9"), name
    return sorted(found, key=order)


def report(text, stuck=False):
    ops.note("bao", text)
    write_json(STATUS, {"text": text, "stuck": stuck, "at": now().isoformat()})


def drawn_today():
    today = now().date().isoformat()
    return sum(day == today for name in names() for item in state(name)["files"].values() for day in item.get("drawn", []))


# --- What a picture needs ---------------------------------------------------

def shots(made):
    """Every picture of a story by file name. dong-NN, dong-NN-2... are the next moments of canh-NN."""
    scenes = [scene for post in made["posts"] for scene in post["scenes"]]
    later = [item for post in made["posts"] for scene in story.moving(post) for item in story.later(scene)]
    return {item["file"]: item for item in (*made["characters"], *made["locations"], made["cover"], *scenes, *later)}


def designs(made):
    return [item["file"] for item in (*made["characters"], *made["locations"])]


def post_files(made, index):
    post = made["posts"][index - 1]
    return ["bia"] + [scene["file"] for scene in post["scenes"]] + [item["file"] for scene in story.moving(post) for item in story.later(scene)]


def passed(data, file):
    return bool(data["files"].get(file, {}).get("ok"))


def given_up(data, file):
    """A moment Codex could not draw, or one that would be drawn from such a moment."""
    stem, _, step = file[5:].partition("-")
    return file.startswith("dong-") and any(data["files"].get(f"dong-{stem}" + (f"-{number}" if number > 1 else ""), {}).get("failed")
                                            for number in range(1, int(step or 1) + 1))


def to_draw(made, data):
    """Pictures whose references are ready, in story order."""
    everything, wanted = shots(made), designs(made)
    if data.get("locked"):
        for index in range(1, len(made["posts"]) + 1):
            if not data["posts"].get(str(index), {}).get("status"):
                wanted += post_files(made, index)
    ready = []
    for file in dict.fromkeys(wanted):
        item = data["files"].get(file, {})
        if item.get("done") or item.get("failed"):
            continue
        # A design that shares a face, and a second moment, wait until the first picture has passed.
        if file.startswith(("nv-", "dong-")) and not all(passed(data, needed) for needed in everything[file]["attach"]):
            continue
        ready.append(file)
    return ready


def make(name, made, file):
    """Draw one picture with Codex and write down the result."""
    folder, shot = STORIES / name, shots(made)[file]
    data = state(name)
    note = data["files"].get(file, {}).get("note")
    brief = shot["prompt"] + (f"\nFIX FROM THE LAST TRY, this comes first: {note}" if note else "")
    if file.startswith("dong-"):
        references = [story.picture(folder, shot["attach"][0])]
    else:
        look_up = story.locked_picture if data.get("locked") else story.picture
        designs_of = [look_up(folder, other) for other in shot["attach"]]
        if len(designs_of) > 4:  # see story.groups: the third and fourth person share one picture
            pair = folder / f"doi-{file}.jpg"
            story.sheet({path.stem: path for path in designs_of[2:4]}, pair, 2, 1080)
            designs_of[2:4] = [pair]
        references = [codex.style_board()] + designs_of

    def started(thread):
        with MAKING, edit_json(state_path(name)) as data:
            entry(data, file)["thread"] = thread

    target, used, problem = folder / "images" / f"{file}.png", None, None
    old = data["files"].get(file, {}).get("thread")
    if not (old and codex.collect(old, target)):  # an interrupted run may already have finished this picture
        try:
            used = codex.draw(brief, references, target, started, video=file.startswith("dong-"))
        except codex.Busy:
            raise
        except (StudioError, OSError) as error:
            problem = str(error)[:300]
    ops.note("ve-loi" if problem else "ve", f"{name}/{file}")
    with MAKING, edit_json(state_path(name)) as data:
        item = entry(data, file)
        item.pop("thread", None)
        item.setdefault("drawn", []).append(now().date().isoformat())
        item["bad"] = item.get("bad", 0) + 1 if problem else 0
        if not problem:
            item["done"] = True
        elif item["bad"] >= 2:
            item["failed"] = problem
    log(f"{file}: {problem or 'xong'}")
    return used


# --- Codex in the background ------------------------------------------------

def drawing():
    """True while a drawing run is alive. It refreshes its mark every few seconds."""
    mark = read_json(DRAWER, {})
    return bool(mark) and time.time() - mark["beat"] < 60


def draw():
    """Draw everything that can be drawn, several Codex runs at a time, and wait for new work for a while."""
    if drawing():
        raise StudioError("Codex đang vẽ rồi")
    running, idle, stop = {}, time.time(), ""
    with futures.ThreadPoolExecutor(CODEX["parallel"]) as pool:
        try:
            while True:
                write_json(DRAWER, {"beat": time.time(), "pid": os.getpid(), "files": sorted(running.values())})
                if not running:
                    time.sleep(5)
                done, _ = futures.wait(running, timeout=5, return_when=futures.FIRST_COMPLETED)
                for job in done:
                    running.pop(job)
                    try:
                        used = job.result()
                        if used is not None and used >= CODEX["weekly_stop_percent"]:
                            stop = f"Codex đã dùng {used:.0f}% hạn mức tuần của gói ChatGPT; dừng để chừa phần cho bạn"
                    except codex.Busy as error:
                        stop = f"Gói ChatGPT hết lượt vẽ: {error}"
                if not stop and day_full(len(running)):
                    stop = "Đã đủ số ảnh của hôm nay, lần chạy sau vẽ tiếp"
                if not stop:
                    for name in names():
                        made = story.load(name)
                        for file in to_draw(made, state(name)):
                            if len(running) >= CODEX["parallel"] or day_full(len(running)):
                                break
                            if (name, file) not in running.values():
                                running[pool.submit(make, name, made, file)] = (name, file)
                if running:
                    idle = time.time()
                elif stop or time.time() - idle > 600:  # Claude's verdicts unlock more pictures, so stay a while
                    break
        finally:
            DRAWER.unlink(missing_ok=True)
    if stop:
        report(stop, True)
    log(stop or "Hết ảnh cần vẽ")


# --- Claude's next job ------------------------------------------------------

CHECKS = {
    "thiet-ke": ["đúng nét vẽ mẫu: viền mực, mắt, tóc, bảng màu; không giống ảnh chụp", "đủ từng chi tiết trong mô tả khóa",
                 "tay, mặt, số ngón bình thường", "không có chữ, logo", "không trùng nhân vật của kênh mẫu", "bối cảnh không có người"],
    "canh": ["mặt, tóc, áo, vật nhận diện trùng ảnh thiết kế", "đúng hành động, đủ người, không thừa người",
             "đúng bối cảnh và ánh sáng", "tay, mặt, số ngón bình thường", "không có chữ đọc được", "mặt, tay, đạo cụ, chân nếu truyện nhắc tới: nằm trọn trên vạch cam, vì dưới vạch bị chữ che",
             "đúng nét vẽ mẫu", "không máu me, không trẻ em bị hại"],
    "dong": ["khung hình, mặt, áo, nền không đổi so với cảnh gốc", "có đúng thay đổi nhỏ đã mô tả"],
}


def inspection(name, made, data):
    """A few finished pictures Claude has not judged yet, next to the designs they must match."""
    folder, everything = STORIES / name, shots(made)
    waiting = [file for file in everything if data["files"].get(file, {}).get("done") and not passed(data, file)]
    if not waiting:
        return None
    kind = lambda file: "thiet-ke" if file in designs(made) else "dong" if file.startswith("dong-") else "canh"
    group = [file for file in waiting if kind(file) == kind(waiting[0])][:LOOK_AT]
    beside = list(dict.fromkeys(other for file in group for other in everything[file]["attach"] if other not in group))
    target = folder / "soat.jpg"
    story.sheet({file: story.picture(folder, file) for file in group}, target, limit=0 if kind(group[0]) == "thiet-ke" else .62)
    pictures = [str(target)]
    if beside:
        story.sheet({file: story.picture(folder, file) for file in beside}, folder / "soat-mau.jpg", 4, 480)
        pictures.append(str(folder / "soat-mau.jpg"))
    if kind(group[0]) == "thiet-ke":
        pictures.append(str(codex.style_board()))
    lines = lambda prompt: prompt.split("\n")
    return {"do": "soat", "story": name, "pictures": pictures, "checks": CHECKS[kind(group[0])], "files": [
        {"file": file, "must_show": [line for line in lines(everything[file]["prompt"]) if line.startswith(("SHOT", "- ", "Character", "Background", "Edit"))],
         "redo_left": LIMITS["auto_redo_per_image"] - data["files"][file].get("redone", 0)} for file in group]}


def story_job(name):
    """The next job for one story, or None when every post is with the owner."""
    made, data, folder = story.load(name), state(name), STORIES / name
    # A finished episode comes first: pictures of the next one, still being drawn, must not hold it up.
    for index in range(1, len(made["posts"]) + 1):
        progress = data["posts"].get(str(index), {})
        if progress.get("status") == "kiem-cuoi":
            return {"do": "kiem-cuoi", "story": name, "index": index, "picture": str(folder / f"bai-{index}" / "kiem-cuoi.jpg"),
                    "video": str(folder / f"bai-{index}" / "video.mp4"), "checks": [
                        "chữ đúng chính tả, không che mặt, không tràn", "thứ tự cảnh kể được truyện", "lời khớp hình",
                        "nhân vật giống nhau xuyên suốt", "khung video không lỗi"]}
        # A second moment that failed is not worth stopping for: the scene keeps its camera move and fog.
        if not progress.get("status") and all(passed(data, file) or given_up(data, file)
                                              for file in post_files(made, index)):
            if voice.wanted() and not voice.path(name, index).is_file():
                text, cast = voice.script(made, made["posts"][index - 1])
                return {"do": "giong", "story": name, "index": index, "voices": cast, "save_as": str(voice.path(name, index)), "text": text}
            return {"do": "ghep", "story": name, "index": index, "made": made}
    job = inspection(name, made, data)
    if job:
        return job
    if not data.get("locked") and all(passed(data, file) for file in designs(made)):
        story.lock_pictures(folder, designs(made))
        with edit_json(state_path(name)) as data:
            data["locked"] = now().isoformat()
        log(f"Đã khóa {len(designs(made))} ảnh nhân vật và bối cảnh của {name}")
        return story_job(name)
    refused = [file for file, item in data["files"].items() if item.get("failed") and (made["film"] or not file.startswith("dong-"))]
    if refused:
        return {"do": "dung", "story": name, "stuck": True,
                "reason": f"Codex không vẽ được {', '.join(refused)}: {data['files'][refused[0]]['failed']}"}
    if to_draw(made, data):
        if drawing():
            return {"do": "cho", "story": name, "reason": "Codex đang vẽ", "files": read_json(DRAWER, {}).get("files", [])}
        if day_full():
            return {"do": "dung", "reason": "Đã đủ số ảnh của hôm nay, lần chạy sau vẽ tiếp"}
        return {"do": "ve", "story": name, "command": "python -m studio draw"}
    return None


def experimental(name):
    """A story the owner marked `thu_nghiem`: drawn and checked like any other, but never planned for posting or counted as waiting."""
    try:  # story.load() returns the picture plan, which has no such flag: read the story file itself
        return bool(story.read_json(story.STORIES / f"{name}.json").get("thu_nghiem"))
    except (OSError, ValueError, KeyError, AttributeError):
        return False


def waiting_posts():
    return sum(post.get("status") in ("cho-duyet", "da-duyet") for name in names() if not experimental(name)
               for post in state(name)["posts"].values())


def scheduled_posts():
    """Posts whose platform will publish them later: they no longer wait for the owner, but they pile up."""
    return sum(post.get("status") == "da-hen" for name in names() for post in state(name)["posts"].values())


def plan():
    """Hand out the next free posting slots to finished posts, taking turns between stories.

    Posts with a warning are no longer held: since 16/12/2026 the owner checks by hand afterwards and deletes what is wrong,
    so `held` stays in the result (always empty) for old callers. A story's episodes keep their order, so a later
    episode is only planned once every episode before it is posted, scheduled or planned.
    """
    every = {name: state(name)["posts"] for name in names()}
    taken = {moment for posts in every.values() for post in posts.values()
             for moment in [post.get("scheduled", {}).get("tiktok")] if moment}
    queues, held = {}, []
    for name, posts in every.items():
        if experimental(name):
            continue
        files = state(name)["files"]
        made, blocked = story.load(name), False
        for index in range(1, len(made["posts"]) + 1):
            post = posts.get(str(index), {})
            # A post that only has its YouTube hour still needs one on TikTok.
            if post.get("status") == "da-dang" or post.get("scheduled", {}).get("tiktok"):
                continue
            if blocked or post.get("status") not in ("cho-duyet", "da-duyet", "da-hen"):
                blocked = True
                continue
            queues.setdefault(name, []).append(index)
    last = {name: max([post.get("scheduled", {}).get("tiktok", "") for post in posts.values()] or [""])
            for name, posts in every.items()}
    order, total = [], sum(map(len, queues.values()))
    while len(order) < total:
        for name in sorted((name for name in queues if queues[name]), key=lambda name: (last[name], name)):
            order.append((name, queues[name].pop(0)))
            last[name] = "~"  # whoever just went to the back of the line
    # One film a day at the film hour; the short posts share the other hours.
    known = phim.every()
    taken |= {film["tiktok_at"] for film in known.values() if film.get("tiktok_at")}
    # The two platforms are filled separately: YouTube goes by itself, TikTok may wait for the owner to pick the file.
    films = [{"story": name, "film": True, "file": film["file"], "tiktok": film.get("tiktok_at"), "youtube": film.get("youtube_at"),
              "left": [platform for platform in ("tiktok", "youtube") if not film.get(f"{platform}_at")]}
             for name, film in known.items() if not (film.get("tiktok_at") and film.get("youtube_at"))]
    evening = schedule.youtube_time(f"2026-01-01T{schedule.FILM_HOUR}:00+07:00")[11:16]
    for platform, hour, used in (("tiktok", schedule.FILM_HOUR, taken),
                                 ("youtube", evening, {film["youtube_at"] for film in known.values() if film.get("youtube_at")})):
        missing = [film for film in films if platform in film["left"]]
        for film, moment in zip(missing, schedule.next_slots([hour], len(missing), used)):
            film[platform] = moment
    taken |= {film["tiktok"] for film in films}
    plan_ = []
    for (name, index), moment in zip(order, schedule.next_slots(schedule.RULES["daily_times"], len(order), taken)):
        hour = every[name][str(index)].get("scheduled", {}).get("youtube")
        plan_.append({"story": name, "index": index, "tiktok": moment, "youtube": hour or schedule.youtube_time(moment),
                      "left": ["tiktok"] if hour else ["tiktok", "youtube"]})
    # TikTok is set but YouTube is not: an upload limit or an error stopped it, so the next run finishes the job.
    half = [{"story": name, "index": int(index), "youtube": schedule.youtube_time(post["scheduled"]["tiktok"])}
             for name, posts in every.items() for index, post in posts.items()
             if post.get("scheduled", {}).get("tiktok") and not post["scheduled"].get("youtube") and not post.get("youtube_url")
             and not experimental(name)]
    # Its own YouTube hour may have passed: take the next one nobody else has.
    busy = {item["youtube"] for item in (*films, *plan_, *half)} | {film["youtube_at"] for film in known.values() if film.get("youtube_at")} | {
        post["scheduled"]["youtube"] for posts in every.values() for post in posts.values() if post.get("scheduled", {}).get("youtube")}
    given = {post["scheduled"]["youtube"] for posts in every.values() for post in posts.values() if post.get("scheduled", {}).get("youtube")}
    late = [item for item in half if parse_time(item["youtube"]) <= now() + dt.timedelta(minutes=schedule.LEAD_MINUTES)]
    late += [item for item in plan_ if "youtube" in item["left"] and item["youtube"] in given]
    hours = [schedule.youtube_time(f"2026-01-01T{clock}:00+07:00")[11:16] for clock in schedule.RULES["daily_times"]]
    for item, moment in zip(late, schedule.next_slots(hours, len(late), busy)):
        item["youtube"] = moment
    return {"films": films, "plan": plan_, "youtube_left": half, "held": held}


def day_full(running=0):
    """The daily picture limit, when the owner has set one (`null` means no limit; the weekly stop still applies)."""
    cap = LIMITS.get("images_per_day")
    return bool(cap) and drawn_today() + running >= cap


def next_job(first=None):
    """Return the next job. Joining slides and video needs no judgement, so it happens here at once.

    `first` names one story to work on before the others.
    """
    while True:
        job = None
        for name in sorted(names(), key=lambda name: name != first):
            if "started" not in state(name):
                with edit_json(state_path(name)) as data:
                    data["started"] = now().isoformat()
            job = story_job(name)
            if job:
                break
        if not job:
            count = waiting_posts()
            backlog = scheduled_posts()
            if backlog >= LIMITS["posts_scheduled"]:
                job = {"do": "dung", "reason": f"Đã hẹn sẵn {backlog} bài chờ đăng; chưa viết truyện mới"}
            elif count >= LIMITS["posts_waiting"]:
                job = {"do": "dung", "reason": f"Có {count} bài đang chờ bạn duyệt hoặc đăng; chưa viết truyện mới"}
            else:
                recent = [read_json(STORIES / f"{name}.json")["niche"] for name in names()[-3:]]
                niche = research.best_niche(recent)
                return {"do": "viet", "niche": niche["label"], "ideas": niche["ideas"],
                        "avoid_titles": story.taken_titles(),
                        "posts": [CONFIG["story"]["posts_min"], CONFIG["story"]["posts_max"]],
                        "save_as": "stories/<series>.json"}
        if job["do"] == "ghep":
            index, folder = job["index"], STORIES / name
            story.slides(job["made"], folder, index)
            if voice.wanted():
                story.video(job["made"], folder, index, voice=voice.path(name, index), outro=voice.outro(), spoken=voice.timing(name, index, job["made"]["posts"][index - 1]))
            else:
                story.video(job["made"], folder, index)
            post = folder / f"bai-{index}"
            story.sheet({path.stem: path for path in sorted(post.glob("[0-9]*.jpg"))}, post / "kiem-cuoi.jpg", 4, 480)
            with edit_json(state_path(name)) as data:
                data.setdefault("posts", {})[str(index)] = {"status": "kiem-cuoi", "ready_at": now().isoformat()}
            continue
        if job["do"] == "dung":
            report(job["reason"], job.get("stuck", False))
        return job


# --- Claude's verdicts ------------------------------------------------------

def finished(name, file):
    if file not in shots(story.load(name)):
        raise StudioError(f"Truyện {name} không có ảnh {file}")
    if not state(name)["files"].get(file, {}).get("done"):
        raise StudioError(f"{file} chưa vẽ xong")


def approve(name, file):
    """Claude compared the picture with its design and found nothing wrong."""
    finished(name, file)
    with edit_json(state_path(name)) as data:
        entry(data, file)["ok"] = True
        entry(data, file).pop("flag", None)


def flag(name, file, note):
    """Let a picture through with a warning for the owner, only once the automatic redraws are used up."""
    finished(name, file)
    with edit_json(state_path(name)) as data:
        item = entry(data, file)
        if item.get("redone", 0) < LIMITS["auto_redo_per_image"]:
            raise StudioError(f"{file} còn lượt vẽ lại; dùng redo")
        if file.startswith(("nv-", "bc-")):
            raise StudioError("Thiết kế lỗi thì không được khóa; báo chủ kênh bằng stuck")
        item.update(ok=True, flag=note[:300])
    ops.note("flag", f"{name}/{file}")


SKIPPED = "Codex hết lượt ở mọi không gian; cảnh giữ chuyển động máy và video thật"


def skip_moments(name, undo=False):
    """Codex has no allowance left anywhere: the next moments not drawn yet are given up so the episode can be built from what exists.

    A scene without its next moment keeps its camera move and fog, or its real video. `undo` lets Codex draw them again.
    """
    from . import quay
    made = story.load(name)
    if not undo and quay.window()[0] < CONFIG["quay"]["stop_percent"] and len(codex.homes()) < 2:
        raise StudioError("Codex còn lượt; vẽ bằng Codex, không bỏ khung")
    changed = []
    with MAKING, edit_json(state_path(name)) as data:
        data.setdefault("files", {})
        for file in shots(made):
            item = data["files"].get(file, {})
            if not file.startswith("dong-"):
                continue
            if undo and item.get("failed") == SKIPPED:
                item.pop("failed"), item.pop("bad", None)
                changed.append(file)
            elif not undo and not item.get("done") and not item.get("failed"):
                entry(data, file)["failed"] = SKIPPED
                changed.append(file)
    ops.note("bo-khung" if not undo else "ve-lai-khung", f"{name} {len(changed)}")
    return changed


def rebuild(name, index):
    """Build an episode again (new video clips arrived). Only while it has not been released to the owner."""
    index = str(index)
    with edit_json(state_path(name)) as data:
        status = data.get("posts", {}).get(index, {}).get("status")
        if status not in ("kiem-cuoi", "cho-duyet") or data["posts"][index].get("scheduled"):
            raise StudioError(f"Bài {index} đang ở trạng thái {status}; chỉ dựng lại được bài chưa hẹn giờ")
        data["posts"].pop(index)
    ops.note("dung-lai", f"{name} {index}")


def release(name, index):
    """Claude checked the finished slides and video of one post; hand it to the owner."""
    with edit_json(state_path(name)) as data:
        post = data.get("posts", {}).get(str(index), {})
        if post.get("status") != "kiem-cuoi":
            raise StudioError("Bài chưa tới bước kiểm cuối")
        post["status"] = "cho-duyet"
    report(f"Bài {index} của {story.load(name)['name']} đã qua kiểm duyệt, sẽ tự hẹn giờ đăng")


def redo(name, file, note, by_owner=False):
    """Ask for a picture again. Claude may do this a limited number of times; the owner always may."""
    ops.note("redo-chu" if by_owner else "redo", f"{name}/{file}")
    made = story.load(name)
    if file not in shots(made):
        raise StudioError(f"Truyện {name} không có ảnh {file}")
    touched = [str(index) for index in range(1, len(made["posts"]) + 1) if file in post_files(made, index)]
    with edit_json(state_path(name)) as data:
        item, posts = entry(data, file), data.setdefault("posts", {})
        if not item.get("done") and not item.get("failed"):
            raise StudioError(f"{file} đang chờ vẽ")
        if not by_owner and item.get("redone", 0) >= LIMITS["auto_redo_per_image"]:
            raise StudioError(f"{file} đã hết lượt tự vẽ lại; dùng flag để chủ kênh quyết định")
        if data.get("locked") and file in designs(made):
            raise StudioError("Nhân vật và bối cảnh đã khóa, không vẽ lại được")
        if file != "bia" and any(posts.get(index, {}).get("status") in ("da-dang", "da-hen") for index in touched):
            raise StudioError("Bài đã đăng, không vẽ lại được")
        old = STORIES / name / "images" / "cu"
        old.mkdir(parents=True, exist_ok=True)
        # Every later moment made from the old picture is stale too.
        every = list(shots(made))
        chain = [other for other in every if file.startswith(("canh-", "dong-")) and other.startswith("dong-" + file[5:7])]
        for target in {file, *(chain if file.startswith("canh-") else chain[chain.index(file):] if file in chain else [])}:
            for path in (STORIES / name / "images").glob(target + ".*"):
                shutil.move(path, old / f"{target}-{now():%d%H%M%S}{path.suffix}")
            for key in ("done", "ok", "flag", "failed", "bad", "thread"):
                data["files"].get(target, {}).pop(key, None)
        item["note"] = note[:400]
        item["redone"] = 0 if by_owner else item.get("redone", 0) + 1
        for index in touched:
            if posts.get(index, {}).get("status") not in ("da-dang", "da-hen"):
                posts.pop(index, None)


# --- The owner's side -------------------------------------------------------

STEPS = {"duyet": "cho-duyet", "bo-duyet": "da-duyet", "da-dang": "da-duyet", "luot-xem": "da-dang"}


def decide(name, index, action, views=None):
    with edit_json(state_path(name)) as data:
        post = data.get("posts", {}).get(str(index), {})
        if post.get("status") != STEPS[action]:
            raise StudioError("Bài không ở đúng bước này; tải lại trang")
        if action == "duyet":
            post.update(status="da-duyet", approved_at=now().isoformat())
            try:
                mine = post_files(story.load(name), int(index))
            except (StudioError, KeyError, IndexError):
                mine = []
            for file in mine:   # the owner saw the warnings and let the post go
                if data.get("files", {}).get(file, {}).get("flag"):
                    data["files"][file]["flag_seen"] = True
        elif action == "bo-duyet":
            post.update(status="cho-duyet")
        elif action == "da-dang":
            post.update(status="da-dang", posted_at=now().isoformat())
        else:
            post["views"] = max(0, int(views))


LINKS = {"url": ("TikTok", r"https://(www\.)?tiktok\.com/@[\w.]+/(photo|video)/\d+.*"),
         "youtube_url": ("YouTube", r"https://((www\.)?youtube\.com/shorts/|youtu\.be/)[\w-]{11}([?/].*)?")}


def scheduled(name, index, platform, when):
    """The owner approved this post and the platform itself will publish it at `when` (ISO time)."""
    names_, moment = {label.lower(): label for label, _ in LINKS.values()}, parse_time(when)
    if platform not in names_:
        raise StudioError("Nơi đăng phải là tiktok hoặc youtube")
    if moment <= now():
        raise StudioError("Giờ hẹn đã qua")
    with edit_json(state_path(name)) as data:
        post = data.get("posts", {}).get(str(index), {})
        # YouTube may follow a post that is already live on TikTok.
        late = platform == "youtube" and post.get("status") == "da-dang"
        if post.get("status") not in ("cho-duyet", "da-duyet", "da-hen") and not late:
            raise StudioError("Bài chưa qua kiểm cuối hoặc đã đăng rồi")
        if platform in post.get("scheduled", {}):
            raise StudioError(f"Bài đã hẹn giờ trên {names_[platform]} rồi")
        post.setdefault("scheduled", {})[platform] = moment.isoformat()
        post["status"] = "da-dang" if late else "da-hen"
    report(f"Đã hẹn bài {index} của {story.load(name)['name']} lên {names_[platform]} lúc {moment:%H:%M %d/%m}")


def posted(name, index, url):
    """Claude published this post after the owner said yes in chat. Each platform is recorded once.

    TikTok moves the post on, because the posting hours are learnt from its views.
    """
    field = next((field for field, (_, shape) in LINKS.items() if re.fullmatch(shape, url)), None)
    if not field:
        raise StudioError("Liên kết phải là một bài trên TikTok hoặc YouTube Shorts")
    with edit_json(state_path(name)) as data:
        post = data.get("posts", {}).get(str(index), {})
        if post.get("status") not in ("cho-duyet", "da-duyet", "da-hen", "da-dang"):
            raise StudioError("Bài chưa qua kiểm cuối")
        if post.get(field) or (field == "url" and post["status"] == "da-dang"):
            raise StudioError(f"Bài đã đăng trên {LINKS[field][0]} rồi")
        post[field] = url
        if field == "url":
            planned = post.get("scheduled", {}).get("tiktok")  # a scheduled post went live then, not now
            post.update(status="da-dang", posted_at=planned if planned and parse_time(planned) <= now() else now().isoformat())
    report(f"Đã đăng bài {index} của {story.load(name)['name']} lên {LINKS[field][0]}")


def overview():
    """Everything the review page shows."""
    posts = []
    for name in names():
        data = state(name)
        try:
            made = story.load(name)
        except StudioError as error:
            posts.append({"story": name, "error": str(error)})
            continue
        drawn = sum(bool(item.get("done")) for item in data["files"].values())
        for index, post in enumerate(made["posts"], 1):
            progress = data["posts"].get(str(index), {})
            posts.append({"story": name, "name": made["name"], "index": index, "arc": post["arc"], "caption": post["caption"],
                          "status": progress["status"] if progress.get("status", "kiem-cuoi") != "kiem-cuoi" else "dang-lam",
                          "flags": [[file, data["files"][file]["flag"]] for file in post_files(made, index)
                                    if data["files"].get(file, {}).get("flag")], "version": progress.get("ready_at"),
                          "posted_at": progress.get("posted_at"), "scheduled": progress.get("scheduled"), "views": progress.get("views"),
                          "files": ["bia"] + [scene["file"] for scene in post["scenes"]],
                          "drawn": drawn, "total": len(shots(made))})
    posted = [post for post in posts if post.get("status") == "da-dang"]
    slots = schedule.run([post for post in posted if post["views"] is not None])
    approved = [post for post in posts if post.get("status") == "da-duyet"]
    for post, moment in zip(approved, schedule.next_slots(slots["chosen"], len(approved))):
        post["slot"] = moment
    for post in posted:
        post["ask_views"] = post["views"] is None and (now() - parse_time(post["posted_at"])).days >= 2
    return {"posts": posts, "status": read_json(STATUS, {}), "slots": slots, "insight": read_json(STORIES / "phan-tich" / "bao-cao.json", {}),
            "drawing": [file for _, file in read_json(DRAWER, {}).get("files", [])] if drawing() else []}
