"""Film movement: real in-between frames from a few drawn poses of one shot.

Codex draws the key poses (canh-07, dong-07, dong-07-2...). Here every frame between two poses is made from the optical
flow between them, so a hand, a head or a ship travels instead of dissolving. The air, the light and a slow breath keep
moving while a pose is held. Runs on the CPU, no video model involved.
"""
import math
import subprocess

import numpy as np

from . import cards
from .common import StudioError

QUICK, SLOW = .34, 2.6  # seconds one movement takes: a leap, and a movement that can be followed point by point
LEAN = .07        # share of a movement that creeps before and after it
DUST = 46


def _cv():
    try:
        import cv2
    except ImportError as error:
        raise StudioError("Thiếu opencv: chạy `pip install opencv-python-headless`") from error
    return cv2


def flow(first, second):
    """Where every point of one picture goes in the next, measured at half size and smoothed."""
    cv2 = _cv()
    grey = lambda picture: cv2.cvtColor(cv2.resize(picture, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    field = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(grey(first), grey(second), None)
    field = cv2.GaussianBlur(field, (0, 0), 3)
    return cv2.resize(field, (first.shape[1], first.shape[0])) * 2


def agree(there, back):
    """1 where going to the next picture and coming back ends at the same point, 0 where the movement could not be followed."""
    cv2 = _cv()
    high, wide = there.shape[:2]
    rows, columns = np.mgrid[0:high, 0:wide].astype(np.float32)
    home = cv2.remap(back, columns + there[..., 0], rows + there[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    miss = np.linalg.norm(there + home, axis=2)
    return np.clip(1.6 - miss / (2 + .08 * np.linalg.norm(there, axis=2)), 0, 1)


def pair(first, second):
    """The movement between two poses: both flows, and how many seconds it should take.

    A part that cannot be followed stands still and changes by a short mix, so walls and doors never bend.
    A movement that is followed well may take its time; a big leap is played fast, as a real sudden gesture is.
    """
    cv2 = _cv()
    ahead, back = flow(first, second), flow(second, first)
    sure, sure_back = agree(ahead, back), agree(back, ahead)
    changed = cv2.GaussianBlur(cv2.cvtColor(cv2.absdiff(first, second), cv2.COLOR_BGR2GRAY), (0, 0), 4) > 12
    lost = float((1 - sure)[changed].mean()) if changed.any() else 0.0
    seconds = QUICK + (SLOW - QUICK) * max(0.0, 1 - lost / .45)
    # A leap moves whole bodies, not single points: the trusted movement is spread wide and evenly, so a face keeps its shape.
    spread = 4 if seconds > (QUICK + SLOW) / 2 else first.shape[1] / 14
    body = cv2.GaussianBlur(changed.astype(np.float32), (0, 0), first.shape[1] / 40)[..., None]

    def soft(field, mask):
        mask = mask.astype(np.float32)[..., None]
        blur = lambda layer: cv2.GaussianBlur(layer, (0, 0), spread).reshape(*layer.shape[:2], -1)
        return blur(field * mask) / (blur(mask) + .08) * np.clip(body * 1.6, 0, 1)

    return soft(ahead, sure), soft(back, sure_back), seconds


def timeline(lengths, position):
    """Which two poses a moment lies between, and how far. `lengths`: share of the scene each movement takes.

    Around every movement the picture already leans into it and settles after it, so nothing ever stands quite still.
    """
    if not lengths:
        return 0, 0.0
    slot = 1 / len(lengths)
    start = min(int(position / slot), len(lengths) - 1)
    inside, length = position - start * slot, min(lengths[start], slot * .86)
    begin = (slot - length) * (.45 if start == 0 else .5)
    if inside < begin:
        return start, LEAN * (inside / begin) ** 2
    if inside > begin + length:
        rest = (inside - begin - length) / (slot - begin - length)
        return start, 1 - LEAN * (1 - rest) ** 2
    t = (inside - begin) / length
    return start, LEAN + (1 - 2 * LEAN) * t * t * (3 - 2 * t)


def moved(first, second):
    """Mean change between two frames, 0-255."""
    return float(np.abs(first.astype(np.int16) - second.astype(np.int16)).mean())


def frames(poses, count, seed=0):
    """Yield every frame (BGR arrays) of one scene."""
    cv2 = _cv()
    high, wide = poses[0].shape[:2]
    rows, columns = np.mgrid[0:high, 0:wide].astype(np.float32)
    pairs = [pair(a, b) for a, b in zip(poses, poses[1:])]
    lengths = [seconds * cards.FPS / max(1, count) for *_, seconds in pairs]
    random = np.random.default_rng(seed)
    dust = random.random((DUST, 4))
    # Warm bright pixels are lamps: only they flicker.
    warm = [np.clip((pose[..., 2].astype(np.float32) - pose[..., 0] - 40) / 90, 0, 1) for pose in poses]
    warm = [cv2.GaussianBlur(light, (0, 0), 24)[..., None] for light in warm]
    sway = np.clip(1 - rows / high, .15, 1)  # the air moves more high up than on the ground
    for number in range(count):
        seconds = number / cards.FPS
        start, share = timeline(lengths, number / max(1, count - 1))
        # A breath and a light wind: at most about two pixels, long waves, so faces keep their shape.
        wind_x = 1.7 * sway * np.sin(rows / 190 + seconds * 1.1 + seed) * np.sin(columns / 260 + seconds * .7)
        wind_y = 1.6 * math.sin(seconds * 1.75 + seed) * np.sin(math.pi * rows / high)
        def warp(picture, field, amount):
            return cv2.remap(picture, columns + wind_x + field[..., 0] * amount, rows + wind_y + field[..., 1] * amount,
                             cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if pairs and 0 < share:
            ahead, back, _ = pairs[start]
            one, two = warp(poses[start], ahead, -share), warp(poses[start + 1], back, share - 1)
            # Where the two moved pictures agree they mix slowly; where they do not (something appeared), the mix is short, so no double hand or ghost stays.
            apart = cv2.GaussianBlur(cv2.cvtColor(cv2.absdiff(one, two), cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 5)
            steep = 1 + np.clip((apart - 6) / 14, 0, 1) * 5
            blend = np.clip((share - .5) * steep + .5, 0, 1)
            blend = (blend * blend * (3 - 2 * blend))[..., None]
            picture = one * (1 - blend) + two * blend
        else:
            picture = warp(poses[start], np.zeros((1, 1, 2), np.float32), 0)
        flicker = .035 * math.sin(seconds * 9.1 + seed) + .025 * math.sin(seconds * 15.7) + .02 * math.sin(seconds * 3.3)
        picture = np.clip(picture * (1 + flicker * 1.6 * warm[start]), 0, 255).astype(np.uint8)
        glow = np.zeros((high // 2, wide // 2), np.uint8)
        for x, y, size, phase in dust:
            across = (x + .012 * seconds * (1 + size) + .01 * math.sin(seconds + phase * 6)) % 1
            down = (y - .016 * seconds * (.4 + size)) % 1
            shine = int(70 * (.35 + .65 * abs(math.sin(seconds * .8 + phase * 6))) * (.4 + .6 * size))
            cv2.circle(glow, (int(across * wide / 2), int(down * high / 2)), 1 + int(size * 1.6), shine, -1, cv2.LINE_AA)
        glow = cv2.resize(cv2.GaussianBlur(glow, (0, 0), 1.1), (wide, high))
        yield cv2.add(picture, cv2.merge([cv2.convertScaleAbs(glow, alpha=.75), cv2.convertScaleAbs(glow, alpha=.85), glow]))


def film_clip(source, count, wide, high, target):
    """A scene that Codex made as a real video (stories/<story>/phim/<file>.mp4): the same size, speed and length as the other scenes.

    The picture fills the frame, a longer video is cut and a shorter one holds its last frame. Returns the mean movement per frame.
    """
    import imageio_ffmpeg
    cards.ffmpeg("-i", source, "-vf", f"fps={cards.FPS},scale={wide}:{high}:force_original_aspect_ratio=increase,crop={wide}:{high},"
                 f"tpad=stop_mode=clone:stop_duration=30,setsar=1", "-frames:v", count, "-an", "-c:v", "libx264", "-preset", "veryfast",
                 "-crf", "14", "-g", "15", "-pix_fmt", "yuv420p", target)
    return 1.0


def clip(pictures, count, target, seed=0, film=None):
    """Write one scene as a video. `pictures` are PIL images of the same size, in order. Returns the mean movement per frame.

    `film` is a finished video of the scene made by Codex; it replaces the movement worked out from the pictures.
    """
    if film:
        return film_clip(film, count, *pictures[0].size, target)
    import imageio_ffmpeg
    poses = [np.asarray(picture.convert("RGB"))[..., ::-1].copy() for picture in pictures]
    high, wide = poses[0].shape[:2]
    command = [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
               "-s", f"{wide}x{high}", "-r", str(cards.FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14",
               "-g", "15", "-pix_fmt", "yuv420p", str(target)]
    process = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    before, change = None, []
    try:
        for frame in frames(poses, count, seed):
            process.stdin.write(frame.tobytes())
            small = frame[::8, ::8]
            if before is not None:
                change.append(moved(before, small))
            before = small
    except OSError:
        pass  # ffmpeg stopped; its own message follows
    _, problem = process.communicate()
    if process.returncode:
        raise StudioError("FFmpeg lỗi: " + problem.decode("utf-8", "replace")[-300:])
    return sum(change) / max(1, len(change))
