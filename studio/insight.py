"""Look at how posted videos are doing, guess why, and suggest what to try next.

Numbers come from the channel's own TikTok Studio and YouTube Studio pages (never from other
people's accounts). `record` stores one snapshot per post and platform; `analyse` runs every two
hours, writes `stories/phan-tich/bao-cao.json`, and the review page shows it in its own section.

Every cause is a hypothesis with a confidence, not a fact: a young channel has few posts, so the
rules compare a post with the channel's own earlier posts when there are any, and with fixed
starter levels when there are not.
"""
import re
import statistics

from . import research, schedule, story
from .common import STORIES, StudioError, edit_json, now, parse_time, read_json, write_json

OUT = STORIES / "phan-tich" / "bao-cao.json"   # a folder, because every top-level stories/*.json is a story
FIELDS = ("views", "likes", "comments", "shares", "saves", "watch")
STARTER = {"tiktok": 3000, "youtube": 1500}   # views after 24 hours that count as good for a young channel
GOOD = {"likes": 0.04, "comments": 0.003, "shares": 0.003, "saves": 0.005}   # share of views
PLATFORMS = {"tiktok": "TikTok", "youtube": "YouTube"}
CHANGE, MIN_JUMP, SPIKE = 0.15, 20, 3   # a report is repeated only after a 15% move, 20 views, or a 3x faster pace


def record(name, index, platform, metrics):
    """Store one snapshot, e.g. record("ben-pha", 1, "tiktok", "views=1200,likes=80,comments=6")."""
    if platform not in PLATFORMS:
        raise StudioError("Nơi đăng phải là tiktok hoặc youtube")
    values = {}
    for part in str(metrics).split(","):
        key, _, number = part.partition("=")
        if key.strip() not in FIELDS or not re.fullmatch(r"\d+(\.\d+)?", number.strip()):
            raise StudioError(f"Số liệu sai: '{part}'. Dùng views=,likes=,comments=,shares=,saves=,watch= (watch là % xem trung bình)")
        values[key.strip()] = float(number) if "." in number else int(number)
    if "views" not in values:
        raise StudioError("Thiếu views=")
    with edit_json(STORIES / name / "state.json") as data:
        post = data.get("posts", {}).get(str(index), {})
        if post.get("status") != "da-dang":
            raise StudioError("Bài chưa đăng hoặc chưa ghi nhận là đã đăng")
        shots = post.setdefault("stats", {}).setdefault(platform, [])
        shots.append({"at": now().isoformat(), **values})
        del shots[:-60]
        if platform == "tiktok":
            post["views"] = values["views"]


def posted_posts():
    rows = []
    for folder in sorted(STORIES.glob("*/state.json")):
        name = folder.parent.name
        data = read_json(folder) or {}
        try:
            made = story.load(name)
        except StudioError:
            continue
        for index, post in data.get("posts", {}).items():
            if post.get("status") == "da-dang" and post.get("posted_at"):
                rows.append({"story": name, "index": int(index), "name": made["name"], "post": post,
                             "made": made["posts"][int(index) - 1], "flags": sum(bool(item.get("flag")) for item in data.get("files", {}).values())})
    return sorted(rows, key=lambda row: row["post"]["posted_at"])


def views_at(shots, hours, start):
    """Views at roughly `hours` after posting, from the last snapshot not later than that."""
    before = [shot for shot in shots if (parse_time(shot["at"]) - start).total_seconds() / 3600 <= hours + 0.5]
    return before[-1]["views"] if before else None


def baseline(rows, row, platform, hours):
    others = []
    for other in rows:
        shots = other["post"].get("stats", {}).get(platform, [])
        if other is row or not shots:
            continue
        seen = views_at(shots, hours, parse_time(other["post"]["posted_at"]))
        if seen is not None and (parse_time(shots[-1]["at"]) - parse_time(other["post"]["posted_at"])).total_seconds() / 3600 >= hours * 0.9:
            others.append(seen)
    if others:
        return statistics.median(others), f"trung vị {len(others)} bài trước của kênh"
    return STARTER[platform] * min(1.0, max(hours, 2) / 24), "mức khởi điểm của kênh mới (chưa có bài trước để so)"


def verdict_for(ratio, hours):
    if hours < 2:
        return "qua-som", "Quá sớm để kết luận"
    if ratio >= 1.5:
        return "thanh-cong", "Đang thành công"
    if ratio >= 0.6:
        return "on", "Ổn, ngang mức thường"
    return "yeu", "Đang yếu"


def causes_for(row, platform, shots, hours, ratio, rows):
    last, first, post, made = shots[-1], shots[0], row["post"], row["made"]
    views, found = max(last["views"], 1), []

    def add(text, level):
        found.append({"text": text, "confidence": level})

    for key, label in (("likes", "thích"), ("comments", "bình luận"), ("shares", "chia sẻ"), ("saves", "lưu")):
        if key in last and views >= 200:
            rate = last[key] / views
            if rate < GOOD[key] * 0.5:
                add(f"Tỷ lệ {label} thấp ({rate:.1%}, mức tốt khoảng {GOOD[key]:.1%}). " + {
                    "likes": "Người xem dừng lại nhưng nội dung chưa đủ thuyết phục để thích: hook mở đầu hoặc ảnh bìa mạnh hơn phần thân.",
                    "comments": "Câu hỏi cuối bài chưa đủ gợi tranh luận; thử câu hỏi chọn A hoặc B.",
                    "shares": "Bài chưa có khoảnh khắc đủ rợn để gửi bạn bè; dồn cảnh rợn nhất lên sớm.",
                    "saves": "Bài chưa có lý do để xem lại; thêm chi tiết ẩn khiến người xem muốn đọc lại."}[key], "trung bình")
            elif rate >= GOOD[key] * 1.5:
                add(f"Tỷ lệ {label} cao ({rate:.1%}): người xem phản ứng tốt, hãy giữ kiểu mở bài và kết bài này.", "cao")
    if last.get("watch") is not None:
        add(("Người xem bỏ đi sớm (trung bình xem %d%%): hook 3 giây đầu hoặc nhịp video chậm." % last["watch"]) if last["watch"] < 40
            else "Giữ chân tốt (trung bình xem %d%%)." % last["watch"], "cao")
    if len(shots) >= 3 and hours >= 6:
        old = [s for s in shots if (parse_time(last["at"]) - parse_time(s["at"])).total_seconds() / 3600 >= 4]
        if old and last["views"] - old[-1]["views"] < 0.05 * last["views"]:
            add("Đà phân phối đã tắt: 4 giờ gần nhất chỉ thêm dưới 5% tổng lượt xem. Thuật toán không còn đẩy bài này.", "cao")
    posted = parse_time(post["posted_at"])
    chosen = schedule.RULES.get("daily_times") or []
    if chosen and min(abs((posted.hour + posted.minute / 60) - (int(t[:2]) + int(t[3:]) / 60)) for t in chosen) > 1.5:
        add(f"Đăng lúc {posted:%H:%M}, lệch khỏi các giờ vàng đã chọn ({', '.join(chosen)}).", "thấp")
    caption = made["caption"]
    head = caption.strip().splitlines()[0] if caption.strip() else ""
    if len(head.split()) > 18:
        add(f"Dòng đầu caption dài {len(head.split())} từ; người xem chỉ thấy khoảng 1-2 dòng đầu.", "thấp")
    if "?" not in caption:
        add("Caption không có câu hỏi mời bình luận.", "trung bình")
    if row["flags"]:
        add(f"Truyện có {row['flags']} ảnh phải cho qua kèm cảnh báo; chất lượng hình có thể làm giảm giữ chân.", "thấp")
    if row["index"] > 1:
        first_post = next((other for other in rows if other["story"] == row["story"] and other["index"] == 1
                           and other["post"].get("stats", {}).get(platform)), None)
        if first_post:
            ratio_first = views / max(first_post["post"]["stats"][platform][-1]["views"], 1)
            if ratio_first < 0.5:
                add(f"Tập {row['index']} chỉ đạt {ratio_first:.0%} lượt xem của Tập 1: tập trước chưa gài cliffhanger đủ mạnh hoặc người xem chưa theo dõi kênh.", "trung bình")
    same_day = [other for other in rows if other is not row and abs((parse_time(other["post"]["posted_at"]) - posted).total_seconds()) < 6 * 3600]
    if len(same_day) >= 2:
        add("Có từ 3 bài đăng trong vòng 6 giờ: các bài có thể tranh lượt hiển thị của nhau.", "thấp")
    if ratio >= 1.5 and not found:
        add("Chưa thấy điểm yếu nào rõ ràng; bài vượt mức thường nhờ chủ đề, ảnh bìa hoặc giờ đăng. Cần thêm bài để biết yếu tố nào.", "thấp")
    return found


def suggestions_for(items, rows):
    out, own = [], [item for item in items if item["views"] is not None]
    slots = schedule.run([{"published_at": item["posted_at"], "views": item["views"]} for item in own]) if own else schedule.run([])
    out.append(f"Giờ đăng nên ưu tiên: {', '.join(slots['chosen'])} ({slots['status']}).")
    weak = [item for item in own if item["verdict"] == "yeu"]
    strong = [item for item in own if item["verdict"] == "thanh-cong"]
    if len(own) >= 3 and strong and weak:
        out.append("So bài mạnh với bài yếu: giữ kiểu mở đầu và giờ đăng của bài mạnh, đổi đúng một yếu tố ở tập sau để biết nguyên nhân.")
    if any("bình luận" in " ".join(c["text"] for c in item["causes"]) for item in own):
        out.append("Cuối mỗi bài đặt câu hỏi chọn A hoặc B (ví dụ: bạn sẽ trả lời hay im lặng?). Câu hỏi đóng kích thích bình luận hơn câu hỏi mở.")
    out.append("Dồn cảnh rợn nhất và câu hỏi gây tò mò vào ảnh bìa và 2 ảnh đầu; đó là phần quyết định người xem vuốt tiếp hay không.")
    out.append("Mỗi tập kết bằng một chi tiết chưa giải thích (một cái tên, một vật), để người xem theo dõi kênh xem tập sau.")
    try:
        snapshot = research.best_niche([])
        out.append(f"Ngách đang có điểm cao nhất: {snapshot['label']}. Chọn ngách khác ngách vừa làm để tránh người xem chán.")
    except Exception:  # research needs the network; the report must not fail because of it
        pass
    return out


def analyse():
    rows, items = posted_posts(), []
    for row in rows:
        start = parse_time(row["post"]["posted_at"])
        for platform in PLATFORMS:
            shots = row["post"].get("stats", {}).get(platform)
            if not shots:
                continue
            hours = (now() - start).total_seconds() / 3600
            seen_hours = (parse_time(shots[-1]["at"]) - start).total_seconds() / 3600
            base, how = baseline(rows, row, platform, max(seen_hours, 2))
            ratio = shots[-1]["views"] / max(base, 1)
            code, text = verdict_for(ratio, seen_hours)
            items.append({"story": row["story"], "index": row["index"], "name": row["name"], "platform": platform,
                          "posted_at": row["post"]["posted_at"], "age_hours": round(hours, 1), "views": shots[-1]["views"],
                          "latest": shots[-1], "baseline": round(base), "baseline_how": how, "ratio": round(ratio, 2),
                          "verdict": code, "verdict_text": text,
                          "causes": causes_for(row, platform, shots, seen_hours, ratio, rows)})
    waiting = [f"{row['name']} · Tập {row['index']}" for row in rows
               if not any(item["story"] == row["story"] and item["index"] == row["index"] for item in items)]
    old = read_json(OUT) or {}
    before = {(i["story"], i["index"], i["platform"]): i for i in old.get("items", [])}
    notices, moved = [], False
    for item in items:
        last = before.get((item["story"], item["index"], item["platform"]))
        if not last:
            moved = True
            item["rate"] = None
        else:
            hours = max((now() - parse_time(old["at"])).total_seconds() / 3600, 0.1)
            gained = item["views"] - last["views"]
            item["rate"] = round(gained / hours, 1)
            jump = abs(gained) >= max(MIN_JUMP, CHANGE * max(last["views"], 1))
            spike = bool(last.get("rate")) and item["rate"] >= SPIKE * last["rate"] and gained >= MIN_JUMP
            if item["verdict"] != last["verdict"] or jump or spike:
                moved = True
            if spike:
                notices.append(f"{item['name']} Tập {item['index']} trên {PLATFORMS[item['platform']]}: lượt xem tăng đột biến "
                               f"(+{gained:,} trong {hours:.1f} giờ, nhanh gấp {item['rate'] / last['rate']:.1f} lần trước).")
        if item["verdict"] in ("thanh-cong", "yeu") and (not last or last["verdict"] != item["verdict"]):
            notices.append(f"{item['name']} Tập {item['index']} trên {PLATFORMS[item['platform']]}: {item['verdict_text'].lower()} "
                           f"({item['views']:,} lượt xem, {item['ratio']}× {item['baseline_how']}).")
    if waiting != old.get("waiting"):
        moved = True
        if waiting:
            notices.append("Chưa có số liệu để phân tích: " + ", ".join(waiting) + ". Nhập lượt xem hoặc để lần chạy 2 giờ đọc từ TikTok Studio và YouTube Studio.")
    if old and not moved and len(items) == len(old.get("items", [])):
        old["checked_at"] = now().isoformat()   # nothing moved: keep the report and say nothing new
        write_json(OUT, old)
        return {"changed": False, "checked_at": old["checked_at"], "notices": []}
    report = {"at": now().isoformat(), "checked_at": now().isoformat(), "changed": True, "waiting": waiting, "items": items,
              "notices": notices, "suggestions": suggestions_for(items, rows),
              "caution": "Nguyên nhân chỉ là dự đoán dựa trên số liệu hiện có; càng nhiều bài, độ tin cậy càng cao."}
    write_json(OUT, report)
    return report
