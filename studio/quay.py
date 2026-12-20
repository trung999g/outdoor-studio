"""Codex turns a drawn scene into a real video clip: stories/<story>/phim/<scene>.mp4.

The owner chose this style on 20/12/2026: Codex (the video model, `codex.video_model`) takes the scene's pictures and builds a layered,
moving figure over the empty background with its own code, checks its frames and fixes them. The clip replaces the movement that
studio/motion.py would work out from the pictures (see story.video). Scenes without a clip keep the old movement.
"""
import json
import pathlib
import re
import shutil
import subprocess
import time

from . import cards, codex, jobs, ops, story, voice
from .common import CONFIG, ROOT, STORIES, StudioError, log

PEOPLE = re.compile(r"\b(woman|man|girl|maid|worker|visitor|storyteller|children|audience|household|people|boy)\b", re.I)
RULES = """Build one 3:4 film shot (1080x1440, 24 fps, H.264 yuv420p, no sound, no text) of the scene below. Work only in this folder and write the result as `shot.mp4`.

Method: the pictures here are paintings of this very scene and its empty background. Cut the figure(s) into body parts (head, hair, torso, arms, hands, legs, feet, gown) from the paintings, animate them with your own Python code (numpy, OpenCV, Pillow; ffmpeg path in ffmpeg-path.txt; nothing installed, no network), and composite them over ONE fixed background plate made from the empty background picture. Look, light, colours and painting style stay those of the paintings. Your image tool may repaint at most 2 body parts (a hand or a foot) if they cannot be cut cleanly.

What the owner accepted and what he rejected (apply to every figure):
- The rise or the first movement must be natural: weight shifts first, then the body moves; ease in and out.
- Body proportions of the paintings stay constant; shoulder width and hip width never swell (foreshortening up to 6 percent only). Clothing hangs loose with painted folds, never stretched, wavy, transparent or clinging to the body.
- Steps are flat-footed: heel lands first, sole rolls flat, no tiptoe, planted feet do not slide (under 2 px per frame); hair and clothes lag one beat behind the body.
- Hands are natural and relaxed (fingers together with a small spread), never claw-like; arm lengths stay constant (within 5 percent).
- The figure must not look pasted over the room: matching light, soft contact shadow, moving light and drifting dust.
- Never cross-dissolve between two pictures.

REUSE: the folder thu-vien/ holds scripts that worked for earlier scenes of this story (cutting parts with masks, compositing over the plate, the per-frame checks). Read them first and reuse or adapt them instead of writing new code from scratch. Write short new scripts only for what this scene needs.

Budget (hard limits, the owner pays for every step): one render-and-review round, then at most one fix round, and {minutes} minutes in total; stop at the first render whose checks pass. One contact sheet of 16 frames per round. Check shoulder width, hip width, planted-foot slide and arm lengths per frame and write min and max into `bao-cao.md` with the remaining faults, honestly. Stop after round 2.
"""


def folder(name, file):
    return STORIES / name / "phim-codex" / file


def clip_path(name, file):
    return STORIES / name / "phim" / f"{file}.mp4"


def window():
    """Share of Codex's current 5-hour allowance already used, as its newest session reported it, and when it resets."""
    sessions = sorted((codex.HOME / "sessions").rglob("*.jsonl"), key=lambda path: path.stat().st_mtime)
    for path in reversed(sessions[-8:]):
        found = re.findall(r'"primary":\{"used_percent":([\d.]+),"window_minutes":300,"resets_at":(\d+)', path.read_text(encoding="utf-8", errors="replace"))
        if found:
            return float(found[-1][0]), int(found[-1][1])
    return 0.0, 0


def scene_of(made, file):
    for post in made["posts"]:
        for scene in post["scenes"]:
            if scene["file"] == file:
                return post, scene
    raise StudioError(f"Truyện không có cảnh {file}")


def seconds(name, made, post, scene):
    """How long the clip is: the narration of the scene, between 3 and 5 seconds. The rest of the scene holds the last frame under the camera move."""
    try:
        index = made["posts"].index(post) + 1
        return min(5, max(3, round(voice.timing(name, index, post)[post["scenes"].index(scene)]["seconds"])))
    except (StudioError, OSError, KeyError, ValueError):
        return 5


def brief(made, post, scene, length, minutes):
    places = {place["id"]: place for place in made["locations"]}
    moves = scene.get("motion") or []
    moves = [moves] if isinstance(moves, str) else moves
    steps = "\n".join(f"{number}. {move}" for number, move in enumerate(moves, 1)) or "A slow, small natural movement of the figure."
    return (RULES.format(minutes=minutes) + f"""
SCENE: {scene['title']}
Length: exactly {length}.0 seconds.
Camera: {scene['camera']}. Camera move: {scene.get('may_quay', 'day-vao')} (day-vao push in, keo-ra pull out, sang-trai/sang-phai pan, dung-yen still), applied slowly over the whole shot.
What is in the picture: {scene['action']}
Place: {places[scene['location']]['look']}
Movement, in order (the first painting is the start, the next paintings are later moments to reach):
{steps}
Mood: {scene.get('mood', 'dem')}. The line spoken over this shot: "{voice.spoken(scene['voiceover'])}"

FILES in this folder, in the order of the attached pictures: scene.png (start), then move-N.png (later moments, if any), background.png (the empty place), then design-*.png (the locked looks of the people; keep their clothes and faces unchanged, and show no face if the scene says only seen from behind).
""")


def prepare(name, made, file):
    """Copy the scene's pictures into its own folder and write the brief. Returns the folder, the pictures in order and the length."""
    post, scene = scene_of(made, file)
    images, work = STORIES / name / "images", folder(name, file)
    work.mkdir(parents=True, exist_ok=True)
    wanted = [(images / f"{file}.png", "scene.png")]
    wanted += [(images / f"{item['file']}.png", f"move-{number}.png") for number, item in enumerate(story.later(scene), 1)]
    wanted += [(images / f"bc-{scene['location']}.png", "background.png")]
    wanted += [(images / f"nv-{person}.png", f"design-{person}.png") for person in scene["characters"]]
    pictures = []
    for source, target in wanted:
        if source.is_file():
            (work / target).write_bytes(source.read_bytes())
            pictures.append(target)
    if "scene.png" not in pictures or "background.png" not in pictures:
        raise StudioError(f"{file}: thiếu ảnh cảnh hoặc ảnh bối cảnh")
    library = STORIES / name / "phim-codex" / "thu-vien"
    if library.is_dir():  # what worked for the scenes before this one
        shutil.copytree(library, work / "thu-vien", dirs_exist_ok=True)
    ffmpeg = work / "ffmpeg-path.txt"
    import imageio_ffmpeg
    ffmpeg.write_text(imageio_ffmpeg.get_ffmpeg_exe(), encoding="utf-8")
    length = seconds(name, made, post, scene)
    (work / "de-bai.md").write_text(brief(made, post, scene, length, CONFIG["quay"]["minutes"]), encoding="utf-8")
    return work, pictures, length


def run_codex(work, pictures, minutes):
    """One Codex run in the scene's folder. It can write there, nowhere else, and has no network."""
    command = [codex.program(), "exec", "--ignore-user-config", "--skip-git-repo-check", "--json", "-s", "workspace-write", "--no-subagents",
               "-m", CONFIG["codex"]["video_model"], "-c", 'approval_policy="never"', "-c", f'model_reasoning_effort="{CONFIG["codex"]["video_effort"]}"',
               "-c", 'windows.sandbox="elevated"', "-c", "sandbox_workspace_write.network_access=false", "-c", "project_doc_max_bytes=0",
               *(part for name in ("apps", "plugins", "browser_use", "browser_use_external", "in_app_browser", "computer_use", "hooks") for part in ("--disable", name)),
               "-C", str(work), *(part for picture in pictures for part in ("-i", picture)), "--", "-"]
    with open(work / "nhat-ky.jsonl", "wb") as out:
        try:
            subprocess.run(command, input=(work / "de-bai.md").read_bytes(), stdout=out, stderr=subprocess.STDOUT, timeout=minutes * 60 * 2,
                           cwd=work, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except subprocess.TimeoutExpired:
            pass


def make(name, file):
    """Make one scene clip with Codex. Raises codex.Busy when the 5-hour allowance is too far used."""
    made = story.load(name)
    used, resets = window()
    if used >= CONFIG["quay"]["stop_percent"]:
        raise codex.Busy(f"Khung 5 giờ của Codex đã dùng {used:.0f}%, có lại lúc {time.strftime('%H:%M', time.localtime(resets))}")
    work, pictures, length = prepare(name, made, file)
    mark = work / ".dang-lam"  # several scenes run side by side; a scene being made is not started again
    if mark.is_file() and time.time() - mark.stat().st_mtime < 3600:
        raise StudioError(f"{file}: đang có lượt làm cảnh này")
    mark.write_text(str(time.time()))
    try:
        run_codex(work, pictures, CONFIG["quay"]["minutes"])
    finally:
        mark.unlink(missing_ok=True)
    result = work / "shot.mp4"
    if not result.is_file():
        raise StudioError(f"{file}: Codex không xuất shot.mp4, xem {work.name}/nhat-ky.jsonl")
    seconds_made, shape = cards.inspect(result)
    if abs(shape[0] / shape[1] - 0.75) > 0.02 or abs(seconds_made - length) > 1:
        raise StudioError(f"{file}: video {shape}, {seconds_made:.1f} giây, cần khổ 3:4 và {length} giây")
    target = clip_path(name, file)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(result.read_bytes())
    library = STORIES / name / "phim-codex" / "thu-vien"
    library.mkdir(parents=True, exist_ok=True)
    for script in work.glob("*.py"):  # the next scene starts from these scripts
        shutil.copy2(script, library / script.name)
    ops.note("quay", f"{name}/{file}")
    log(f"{file}: video xong ({seconds_made:.1f} giây), khung 5 giờ dùng {window()[0]:.0f}%")


def chosen(made):
    """The scenes that get a real video: `phim_chinh` of the story, or the few scenes with people and the most movement in each episode."""
    if made.get("phim_chinh"):
        return list(made["phim_chinh"])
    picked = []
    for post in made["posts"]:
        scenes = [scene for scene in post["scenes"] if scene["characters"] or PEOPLE.search(scene["action"])]
        scenes.sort(key=lambda scene: -sum(len(step.split()) for step in (scene.get("motion") or []) if isinstance(step, str)))
        picked += [scene["file"] for scene in sorted(scenes[:CONFIG["quay"]["per_episode"]], key=lambda scene: scene["n"])]
    return picked


def pending(name, made):
    """Chosen scenes that have no clip yet, in story order."""
    return [file for file in chosen(made) if not clip_path(name, file).is_file()]


def run(name, *files):
    """Make the clips of the named scenes, or of every scene with people that has none, one after another."""
    made = story.load(name)
    for file in files or pending(name, made):
        if clip_path(name, file).is_file():
            continue
        try:
            make(name, file)
        except codex.Busy as error:
            log(f"Dừng ở {file}: {error}")
            return
        except StudioError as error:
            log(str(error))
