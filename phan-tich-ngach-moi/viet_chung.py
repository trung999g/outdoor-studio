"""Phần dùng chung khi viết truyện "phim" của ngách giải mã: người dẫn Khải, bàn hồ sơ, và hàm ghi tệp truyện."""
import json
from pathlib import Path

KHAI = json.loads(Path("stories/nui-tau.json").read_text(encoding="utf-8"))["characters"][0]
DESK = {"id": "ban", "name": "Bàn hồ sơ", "look": "a small dark study at night, a heavy wooden desk in the centre covered with blurred old newspaper cuttings and folders, a desk lamp with a green glass shade on the left as the only light, a wall of plain cork board with pinned blank papers behind, a closed window on the right"}


def s(title, voice, camera, action, place, motion, move="dung-yen", mood="dem", khai=False):
    return {"title": title, "voiceover": voice, "camera": camera, "action": action, "characters": ["khai"] if khai else [], "location": place,
            "mood": mood, "motion": motion, "may_quay": move}


def write(series, name, title, mark, summary, rules, sources, cover, places, posts):
    data = {"series": series, "name": name, "niche": "Giải mã bí ẩn có thật", "chuyen_dong": "phim", "title": title, "title_highlight": mark,
            "summary": summary, "rules": rules, "sources": [{"name": n, "url": u} for n, u in sources], "cover": cover,
            "characters": [KHAI], "locations": [DESK, *places], "posts": posts}
    Path(f"stories/{series}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
