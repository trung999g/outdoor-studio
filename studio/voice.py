"""The narration of a post: the text to read, and when each word of it is spoken.

Claude makes the reading on Vibi with the channel's fixed voice and saves it as stories/<story>/giong/bai-N.mp3. Here speech
recognition finds the moment of every word, so each picture and each subtitle changes exactly with the voice.
"""
import difflib
import re
import unicodedata

from . import cards
from .common import CONFIG, ROOT, STORIES, StudioError, read_json, write_json

NARRATOR = "Bin - Playful, Friendly & Expressive"
OUTRO = ROOT / "data" / "giong" / "ket-keu-goi.mp3"  # the same closing words for every video, read once by the narrator
OUTRO_TEXT = "Khoan lướt đã! Bấm like và đăng ký kênh, để mình có động lực kể chuyện mới mỗi ngày nhé."
TAIL = 1.2      # seconds the last picture stays after the last word
ENOUGH = 0.75   # share of the script that must be heard, or the reading skipped something


def wanted():
    return bool(CONFIG["story"].get("voice"))


def outro():
    """The closing words that ask for a like and a subscription. Every narrated video ends with them."""
    if not OUTRO.is_file():
        raise StudioError(f"Thiếu giọng đoạn kết {OUTRO.name}: cho {NARRATOR} đọc \"{OUTRO_TEXT}\" trên Vibi rồi lưu vào data/giong")
    return OUTRO


def path(name, index):
    return STORIES / name / "giong" / f"bai-{index}.mp3"


def spoken(text):
    """The words of a reading line without its directions: "[thì thầm] Ai đó?" gives "Ai đó?"."""
    return " ".join(re.sub(r"\[[^\]]*\]", " ", text).split())


def problems(made, post):
    """What is missing before the voices can be made: who says each line, how, and with which voice."""
    cast, found = made.get("giong", {}), []
    if cast.get("ke", {}).get("giong") != NARRATOR:
        found.append(f"giong.ke phải là {NARRATOR}")
    found += [f"giong.{role} thiếu {field}" for role, person in cast.items() for field in ("giong", "tuoi") if not person.get(field)]
    if len({person.get("giong") for person in cast.values()}) < len(cast):
        found.append("hai vai dùng chung một giọng")
    for number, scene in enumerate(post["scenes"], 1):
        lines = scene.get("doc", [])
        if " ".join(spoken(text) for _, text in lines) != " ".join(scene["voiceover"].split()):
            found.append(f"cảnh {number}: doc phải đủ và đúng lời của voiceover")
        if not any("[" in text for _, text in lines):
            found.append(f"cảnh {number}: doc chưa có chỉ dẫn cảm xúc trong ngoặc vuông")
        found += [f"cảnh {number}: vai {role} chưa khai ở giong" for role, _ in lines if role not in cast]
    return found


def script(made, post):
    """The text for Vibi's Dialogue page, with the directions for feeling, and the voice of every speaker in it."""
    found = problems(made, post)
    if found:
        raise StudioError("Lời đọc chưa có cảm xúc hoặc vai: " + "; ".join(found))
    roles = list(made["giong"])  # a role keeps its speaker number in every episode
    text = "\n".join(f"Speaker {roles.index(role) + 1}: {line}" for scene in post["scenes"] for role, line in scene["doc"])
    return text, {f"Speaker {number}": made["giong"][role] for number, role in enumerate(roles, 1)}


def plain(word):
    word = unicodedata.normalize("NFD", word.lower().replace("đ", "d"))
    return re.sub(r"[^a-z0-9]", "", "".join(char for char in word if unicodedata.category(char) != "Mn"))


def hear(file):
    """Every recognised word with its start and end. Kept beside the reading, because it takes a minute."""
    saved = file.with_suffix(".json")
    if saved.is_file() and saved.stat().st_mtime >= file.stat().st_mtime:
        return read_json(saved)
    try:
        from faster_whisper import WhisperModel
    except ImportError as error:
        raise StudioError("Thiếu faster-whisper: chạy `pip install faster-whisper`") from error
    sound = file.with_suffix(".wav")
    cards.ffmpeg("-i", file, "-ac", 1, "-ar", 16000, "-sample_fmt", "s16", sound)
    import wave
    import numpy as np
    with wave.open(str(sound)) as audio:
        samples = np.frombuffer(audio.readframes(audio.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    sound.unlink()
    parts, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(
        samples, language="vi", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    words = [{"w": word.word.strip(), "s": round(float(word.start), 2), "e": round(float(word.end), 2)} for part in parts for word in part.words]
    write_json(saved, words)
    return words


def place(texts, heard, total):
    """Match the script with the heard words. Returns one dict per text: its start, its length, the start of each of its words.

    Digits are heard for spelled-out numbers and names are misheard, so words without a match are spread between their neighbours.
    """
    owner = [(number, word) for number, text in enumerate(texts) for word in text.split()]
    spoken = [word for word in heard if plain(word["w"])]
    blocks = difflib.SequenceMatcher(None, [plain(word) for _, word in owner], [plain(word["w"]) for word in spoken], autojunk=False).get_matching_blocks()
    time = {a + step: (spoken[b + step]["s"], spoken[b + step]["e"]) for a, b, size in blocks for step in range(size)}
    if len(time) < ENOUGH * len(owner):
        raise StudioError(f"Giọng đọc chỉ khớp {len(time) / max(1, len(owner)):.0%} kịch bản; đọc thiếu hoặc sai, tạo lại giọng")
    known = sorted(time)
    for position in range(len(owner)):
        if position in time:
            continue
        before = max((place for place in known if place < position), default=None)
        after = min((place for place in known if place > position), default=None)
        low = time[before][1] if before is not None else 0.0
        high = time[after][0] if after is not None else total
        first, last = (before if before is not None else -1), (after if after is not None else len(owner))
        step = max(0.0, high - low) / (last - first)
        time[position] = (low + step * (position - first - .5), low + step * (position - first))
    starts = []
    for number in range(len(texts)):
        mine = [position for position, (text, _) in enumerate(owner) if text == number]
        begin = time[mine[0]][0]
        # The picture changes in the pause just before the first word, never over the last word of the scene before.
        starts.append(0.0 if not number else max(time[mine[0] - 1][1] + .02, begin - .2))
    ends = [*starts[1:], total + TAIL]
    return [{"start": start, "seconds": end - start,
             "words": [max(0.0, time[position][0] - start) for position, (text, _) in enumerate(owner) if text == number]}
            for number, (start, end) in enumerate(zip(starts, ends))]


def timing(name, index, post):
    file = path(name, index)
    heard = hear(file)
    if not heard:
        raise StudioError("Không nghe ra lời nào trong giọng đọc")
    return place([scene["voiceover"] for scene in post["scenes"]], heard, max(cards.length(file), heard[-1]["e"]))
