"""One long story, several TikTok photo posts: checks, locked prompts, finished slides and video.

Scene numbers run through the whole story and every post shares one title and one cover.
"""
import difflib
import hashlib
import json
import re
import unicodedata

from . import cards
from .common import CONFIG, STORIES, StudioError, read_json, write_json
from .research import reference_posts

STORY = CONFIG["story"]
LOCK_FIELDS = ("face", "hair", "outfit", "signature_prop")
MAX_WORDS = 34  # a slide is read in a few seconds
MOODS = {
    "dem": "cold teal-grey night, one warm amber lamp as the only warm light",
    "am-phu": "cold teal-grey night, ghostly blue light on one side of the faces, drifting fog",
    "hoi-tuong": "flashback look: faded sepia and grey-green, soft edges, almost no colour",
    "am-ap": "warm amber and soft gold light, gentle and safe feeling, teal only in the shadows",
}
STYLE_RULE = ("Attached image 1 is the STYLE BOARD, six sample panels. Match its drawing style closely: line work, face and eye "
              "drawing, skin and hair rendering, colour palette, light and contrast. Take only the style: never copy its people, "
              "clothes, props, places or compositions, and never make a grid of panels.")
FRAME = ("One single vertical 3:4 illustration. Medium or close framing, people large in the frame. Captions will cover the lower part, so every face and "
         "everything the shot is about (hands, held objects, and feet when the ground matters) must sit fully inside the upper 60 percent "
         "of the frame, with the top 8 percent free of faces; the bottom 30 percent fades to plain near-black navy with nothing in it. No readable text anywhere; tickets, signs and "
         "stamps carry only blurred marks.")


def slug(text):
    plain = unicodedata.normalize("NFD", text.replace("đ", "d").replace("Đ", "D"))
    plain = "".join(char for char in plain if not unicodedata.combining(char)).lower()
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-")


def lock_hash(person):
    locked = {field: person[field] for field in (*LOCK_FIELDS, "name", "age")}
    return hashlib.sha256(json.dumps(locked, sort_keys=True).encode()).hexdigest()


def describe(person):
    return (f"{person['name']}, Vietnamese, {person['age']} years old, {person['face']}, {person['hair']}, "
            f"wearing {person['outfit']}, always with {person['signature_prop']}")


def chap_name(post):
    """The name of a chapter: `chap`, or the words after the colon of `arc` ("Bài 1: Gáo nước" gives "Gáo nước")."""
    return (post.get("chap") or post.get("arc", "").partition(":")[2]).strip()


def check(story, taken=()):
    """Return every problem in a story file, so all of them can be fixed in one pass."""
    problems = [f"thiếu {field}" for field in ("series", "name", "niche", "summary", "rules", "title", "title_highlight",
                                                  "cover", "characters", "locations", "posts") if not story.get(field)]
    if problems:
        return problems
    if story["title_highlight"] not in story["title"]:
        problems.append("title_highlight phải nằm trong title")
    if story["series"] != slug(story["series"]) or len(story["series"]) > 24:
        problems.append("series chỉ gồm chữ thường không dấu, số, gạch nối, tối đa 24 ký tự")
    if len(story["title"]) > 60:
        problems.append("title dài quá 60 ký tự, không vừa bìa")
    problems += [f"title quá giống truyện đã có: {other}" for other in taken
                 if difflib.SequenceMatcher(None, slug(story["title"]), slug(other)).ratio() > 0.72][:1]
    if not STORY["posts_min"] <= len(story["posts"]) <= STORY["posts_max"]:
        problems.append(f"cần {STORY['posts_min']}-{STORY['posts_max']} bài")
    people = {person["id"]: person for person in story["characters"]}
    places = {place["id"] for place in story["locations"]}
    for person in people.values():
        problems += [f"nhân vật {person['id']} thiếu {field}" for field in (*LOCK_FIELDS, "name", "age") if not person.get(field)]
        if person.get("same_face_as", person["id"]) not in people:
            problems.append(f"nhân vật {person['id']} trỏ tới khuôn mặt không có")
    used, shots = set(), [("bìa", story["cover"])]
    number = 0
    for index, post in enumerate(story["posts"], 1):
        if not STORY["scenes_min"] <= len(post["scenes"]) <= STORY["scenes_max"]:
            problems.append(f"bài {index} cần {STORY['scenes_min']}-{STORY['scenes_max']} cảnh")
        if not chap_name(post):  # every chapter is named on its cover
            problems.append(f"bài {index} thiếu tên chap (chap, hoặc arc dạng \"Bài {index}: Tên chap\")")
        elif len(chap_name(post)) > 30:
            problems.append(f"tên chap bài {index} dài quá 30 ký tự, không vừa bìa")
        for scene in post["scenes"]:
            number += 1
            shots.append((f"cảnh {number}", scene))
            words = len(scene.get("voiceover", "").split())
            if not 4 <= words <= MAX_WORDS:
                problems.append(f"cảnh {number} cần 4-{MAX_WORDS} từ, đang có {words}")
            problems += [f"cảnh {number} thiếu {field}" for field in ("title", "camera", "action") if not scene.get(field)]
    for label, shot in shots:
        used.update(shot["characters"])
        if len(shot["characters"]) > 4:
            problems.append(f"{label} có quá 4 nhân vật")
        problems += [f"{label} dùng nhân vật chưa khai báo: {name}" for name in shot["characters"] if name not in people]
        if shot["location"] not in places:
            problems.append(f"{label} dùng bối cảnh chưa khai báo: {shot['location']}")
        if shot.get("mood", "dem") not in MOODS:
            problems.append(f"{label} dùng tông màu lạ: {shot['mood']}")
        # A change replaces locked words for one scene, so the words must really be there.
        for name, (old, _) in shot.get("changes", {}).items():
            if name not in shot["characters"] or old not in describe(people.get(name, dict.fromkeys((*LOCK_FIELDS, "name", "age"), ""))):
                problems.append(f"{label} đổi chi tiết không có trong mô tả khóa của {name}")
    problems += [f"nhân vật {name} không xuất hiện" for name in people if name not in used]
    return problems


def lock(story, folder):
    """Remember the description each character was first drawn with and refuse silent changes."""
    path = folder / "khoa.json"
    saved = read_json(path, {})
    for person in story["characters"]:
        digest = lock_hash(person)
        if saved.setdefault(person["id"], digest) != digest:
            raise StudioError(f"Mô tả nhân vật {person['id']} đã đổi sau khi khóa. Muốn đổi thật thì xóa dòng "
                              f"{person['id']} trong {path.name} và vẽ lại mọi cảnh có nhân vật này")
    write_json(path, saved)


def lock_pictures(folder, files):
    """Fix the approved design pictures. Every scene is drawn from them, so they may not change afterwards."""
    path = folder / "khoa.json"
    saved = read_json(path, {})
    saved["anh"] = {file: hashlib.sha256(picture(folder, file).read_bytes()).hexdigest() for file in files}
    write_json(path, saved)


def locked_picture(folder, file):
    """A design picture, refused when it differs from the approved one."""
    path = picture(folder, file)
    if not path or hashlib.sha256(path.read_bytes()).hexdigest() != read_json(folder / "khoa.json", {}).get("anh", {}).get(file):
        raise StudioError(f"Ảnh thiết kế {file} chưa khóa hoặc đã bị đổi")
    return path


def character_prompt(person):
    face = (" Attached image 2 shows the same person at another age: keep the same facial features and beauty marks."
            if person.get("same_face_as") else "")
    return (f"{STYLE_RULE}{face}\nCharacter design sheet of one person, {describe(person)}. Left: full body, front view, head to feet. "
            f"Right: large head and shoulders, three-quarter view. The signature prop is clearly visible, and nothing else is held or added. Neutral expression, "
            f"soft light, plain dark grey background. One vertical 3:4 image.\nSTYLE: {STORY['style']}.\nAVOID: {STORY['negative']}.")


def background_prompt(place):
    return (f"{STYLE_RULE}\nBackground design with no people: {place['look']}. Cold teal-grey night; only the light sources named here are lit, every other lamp is off. Eye-level wide view that clearly "
            f"shows where each object stands. One vertical 3:4 illustration, no text, no people, no figures.\n"
            f"STYLE: {STORY['style']}.\nAVOID: {STORY['negative']}.")


def groups(characters):
    """Codex takes five attached pictures: style, place and three more. A fourth person shares a picture with the third."""
    return [[name] for name in characters] if len(characters) < 4 else [[characters[0]], [characters[1]], list(characters[2:])]


def shot_prompt(shot, people, places):
    """Compose in code, so every scene repeats the locked words exactly."""
    lines = []
    for slot, group in enumerate(groups(shot["characters"]), 2):
        who = [people[name]["name"] for name in group]
        lines.append(f"Attached image {slot} is the locked design of {who[0]}." if len(who) == 1 else
                     f"Attached image {slot} holds two locked designs side by side: {who[0]} on the left half, {who[1]} on the right half.")
    lines.append(f"Attached image {len(lines) + 2} is the locked design of the location.")
    cast = []
    for name in shot["characters"]:
        text = describe(people[name])
        if name in shot.get("changes", {}):
            text = text.replace(*shot["changes"][name])
        cast.append(f"- {text}")
    names = ", ".join(people[name]["name"] for name in shot["characters"]) or "nobody"
    return "\n".join([
        f"{STYLE_RULE}",
        "LOCKED DESIGNS: " + " ".join(lines) + " Draw exactly these faces, hair, clothes, props and this place. Only pose, "
        "expression, camera and light change. The design sheets show a person twice; draw each person once. Left and right always mean the person's own body: "
        "when someone faces the viewer, their left hand is on the right side of the image. Check every wrist and hand for this.",
        f"SHOT: {shot['camera']}. {shot['action']}.",
        f"WHO IS IN THE PICTURE: only {names}, plus distant background figures if the shot names them.\n" + "\n".join(cast),
        f"LOCATION: {places[shot['location']]['look']}.",
        f"LIGHT: {MOODS[shot.get('mood', 'dem')]}.",
        f"STYLE: {STORY['style']}.",
        f"FRAME: {FRAME}",
        f"AVOID: {STORY['negative']}."])


def second_prompt(scene):
    """The same picture a moment later. The video dissolves from the first picture into this one."""
    return (f"Edit attached image 1. Show the very same picture one second later: {scene['motion']}. Make that change small but "
            "clear. Everything else stays pixel-identical: same framing, camera, faces, clothes, place, colours, line work and the "
            "dark empty lower area. One vertical 3:4 image, no text.")


def caption(story, index):
    last = index == len(story["posts"])
    part = "P.Cuối" if last else f"P{index}"
    call = "Follow để nghe truyện mới nhé" if last else f"Follow để xem {'P.Cuối' if index + 1 == len(story['posts']) else f'P{index + 1}'} nhé"
    return f"{story['title'].upper()}/{part}\n{call}\nTruyện hư cấu. Hình ảnh tạo bằng AI.\n{' '.join(STORY['hashtags'][:5])}"


def plan(story):
    """Every picture to make, in the order to make them."""
    people = {person["id"]: person for person in story["characters"]}
    places = {place["id"]: place for place in story["locations"]}
    files = lambda shot: [f"nv-{name}" for name in shot["characters"]] + [f"bc-{shot['location']}"]
    cover = {"camera": "Dramatic story poster, close frontal composition", **story["cover"]}
    posts, number = [], 0
    for index, post in enumerate(story["posts"], 1):
        scenes = []
        for scene in post["scenes"]:
            number += 1
            scenes.append({**scene, "n": number, "file": f"canh-{number:02d}", "attach": files(scene),
                           "prompt": shot_prompt(scene, people, places)})
        posts.append({"episode": f"TẬP {index}" + (" · CUỐI" if index == len(story["posts"]) else ""), "arc": post.get("arc", ""), "chap": chap_name(post),
                      "caption": caption(story, index), "youtube": post.get("youtube", {}), "scenes": scenes})
    return {
        "name": story["name"], "title": story["title"], "title_highlight": story["title_highlight"],
        "summary": story["summary"], "rules": story["rules"],
        "characters": [{**person, "file": f"nv-{person['id']}", "prompt": character_prompt(person),
                        "attach": [f"nv-{person['same_face_as']}"] if person.get("same_face_as") else []}
                       for person in story["characters"]],
        "locations": [{**place, "file": f"bc-{place['id']}", "attach": [], "prompt": background_prompt(place)}
                      for place in story["locations"]],
        "cover": {**cover, "file": "bia", "attach": files(cover), "prompt": shot_prompt(cover, people, places)},
        "posts": posts}


def taken_titles(besides=""):
    stories = [read_json(path) for path in STORIES.glob("*.json") if path.stem not in (besides, "tinh-trang", "dang-ve")]
    return [post["title"] for post in reference_posts()] + [story.get("title", "") for story in stories]


def load(name):
    """Read a story, refuse it when a rule is broken, and return it with its picture plan."""
    try:
        story = read_json(STORIES / f"{name}.json")
        problems = check(story, taken_titles(name)) if story else ["không có tệp"]
        if not problems and story["series"] != name:
            problems = ["series phải trùng tên tệp"]
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        problems = [f"sai định dạng ({type(error).__name__}: {error})"]
    if problems:
        raise StudioError(f"Truyện {name} chưa đạt: " + "; ".join(problems))
    lock(story, STORIES / name)
    return plan(story)


def picture(folder, name):
    return next((path for path in (folder / "images" / (name + ext) for ext in cards.PICTURES) if path.is_file()), None)


def moving(post):
    """Scenes with a written motion get a second picture, up to the configured number per post."""
    return [scene for scene in post["scenes"] if scene.get("motion")][:STORY["moving_scenes"]]


def overlay(made, post, shot, size):
    """The caption card of a scene, or the title card when the shot is the cover."""
    if shot is made["cover"]:
        return cards.cover_card(size, made["title"], made["title_highlight"], post["episode"], post["chap"])
    return cards.scene_card(size, shot)


def slides(made, folder, index):
    """Numbered slides and the caption file for one post."""
    post, size = made["posts"][index - 1], (cards.WIDTH, cards.PHOTO)
    target = folder / f"bai-{index}"
    target.mkdir(parents=True, exist_ok=True)
    for number, shot in enumerate([made["cover"], *post["scenes"]], 1):
        slide = cards.fit(picture(folder, shot["file"]), cards.PHOTO).convert("RGBA")
        slide.alpha_composite(overlay(made, post, shot, size))
        slide.convert("RGB").save(target / f"{number:02d}.jpg", quality=92)
    (target / "caption.txt").write_text(post["caption"], encoding="utf-8")


def video(made, folder, index):
    """The same post as a 9:16 video, rendered by Remotion (video/): eased camera, drifting fog, dissolves, silent track."""
    post, size = made["posts"][index - 1], (cards.WIDTH, cards.HEIGHT)
    build, scenes, total = folder / "build", [], 0
    build.mkdir(exist_ok=True)
    for position, shot in enumerate([made["cover"], *post["scenes"]]):
        seconds = max(3.5, len(shot["voiceover"].split()) / 3 + 1) if position else 2.5  # time to read the card
        frames = round(seconds * cards.FPS)
        total += frames
        name = f"{position:02d}"
        cards.fit(picture(folder, shot["file"]), cards.SHOT).save(build / f"{name}.jpg", quality=94)
        overlay(made, post, shot, size).save(build / f"{name}-chu.png")
        scene = {"still": f"{name}.jpg", "card": f"{name}-chu.png", "frames": frames}
        later = picture(folder, f"dong-{shot['n']:02d}") if position else None
        if later:
            cards.fit(later, cards.SHOT).save(build / f"{name}-sau.jpg", quality=94)
            scene["second"] = f"{name}-sau.jpg"
        scenes.append(scene)
    cards.fog(build / "suong.png")
    silent, draft = build / "khong-tieng.mp4", build / "video.mp4"
    cards.render({"fps": cards.FPS, "width": cards.WIDTH, "height": cards.HEIGHT, "shot": cards.SHOT, "overlap": 14,
                  "panel": "#%02x%02x%02x" % cards.PANEL, "scenes": scenes}, build, silent)
    cards.ffmpeg("-i", silent, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a",
                 "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", draft)
    seconds, shape = cards.inspect(draft)
    if shape != size or abs(seconds - total / cards.FPS) > 1:
        raise StudioError(f"Video bài {index} dựng lỗi: {shape}, {seconds:.1f} giây")
    draft.replace(folder / f"bai-{index}" / "video.mp4")
    for path in build.iterdir():
        path.unlink()


def sheet(paths, target, columns=3, width=640, limit=0):
    """One picture with several, large enough to judge faces, hands and clothes. paths maps a label to a file.

    limit draws a line at that share of the height.
    """
    height = round(width * 4 / 3)
    board = cards.Image.new("RGB", (columns * width, -(-len(paths) // columns) * height))
    draw = cards.ImageDraw.Draw(board)
    for position, (label, path) in enumerate(paths.items()):
        x, y = position % columns * width, position // columns * height
        with cards.Image.open(path) as image:
            board.paste(cards.ImageOps.contain(image.convert("RGB"), (width, height)), (x, y))
        if limit:  # below this line the caption covers the picture
            draw.line((x, y + height * limit, x + width, y + height * limit), fill=cards.CORAL, width=3)
        draw.rectangle((x, y + height - 36, x + 170, y + height), fill=cards.PANEL)
        draw.text((x + 8, y + height - 32), label, font=cards.font("bold", 22), fill=cards.WHITE)
    board.save(target, quality=90)
