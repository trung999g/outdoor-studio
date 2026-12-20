"""Command line: python -m studio <command>"""
import argparse
import json
import sys

import requests

from . import cards, engage, quay, insight, kehoach, jobs, ops, phim, web, progress, research, review, short, story, youtube
from .common import STORIES, StudioError, log


def show(value):
    log(json.dumps(value, ensure_ascii=False, indent=1))


def check(name):
    story.load(name)
    log("Truyện đạt")


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="studio", description="Dây chuyền nội dung Outdoor Studio")
    commands = parser.add_subparsers(dest="command", required=True)

    def add(name, function, text, *fields):
        command = commands.add_parser(name, help=text)
        for field in fields:
            command.add_argument(field)
        command.set_defaults(run=lambda args: function(*(getattr(args, field) for field in fields)))

    add("review", review.serve, "mở trang duyệt bài")
    add("research", research.run, "tìm và chấm điểm ngách")
    add("slots", lambda: show(jobs.overview()["slots"]), "xem giờ đăng gợi ý")
    def next_job(first=None):
        job = jobs.next_job(first)
        progress.update()
        show(job)

    add("next", next_job, "Claude: lấy việc tiếp theo (next <truyện> để làm truyện đó trước)")
    commands.choices["next"].add_argument("story", nargs="?")
    commands.choices["next"].set_defaults(run=lambda args: next_job(args.story))
    add("news", lambda: show(progress.news()), "Claude: các mốc tiến độ mới, chưa báo chủ kênh (mỗi dòng chỉ đưa ra một lần)")
    add("check", check, "Claude: kiểm tra tệp truyện", "story")
    add("quay", lambda name, *files: quay.run(name, *files), "Codex: biến ảnh cảnh thành video thật (quay <truyện> [cảnh...]; bỏ trống = mọi cảnh có người chưa có video)", "story")
    commands.choices["quay"].add_argument("files", nargs="*")
    commands.choices["quay"].set_defaults(run=lambda args: quay.run(args.story, *args.files))
    add("bo-khung", lambda name: show(jobs.skip_moments(name)), "Claude: Codex hết lượt ở mọi không gian, bỏ các khung chuyển động chưa vẽ để dựng tập", "story")
    add("ve-lai-khung", lambda name: show(jobs.skip_moments(name, True)), "Claude: Codex có lại lượt, vẽ lại các khung đã bỏ", "story")
    add("dung-lai", jobs.rebuild, "Claude: dựng lại một tập đang chờ kiểm cuối (có video mới)", "story", "index")
    add("draw", jobs.draw, "Codex: vẽ song song mọi ảnh đang chờ")
    add("ok", jobs.approve, "Claude: ảnh đạt", "story", "file")
    add("redo", jobs.redo, "Claude: ảnh lỗi, Codex vẽ lại", "story", "file", "note")
    add("flag", jobs.flag, "Claude: hết lượt vẽ lại, cho qua kèm cảnh báo", "story", "file", "note")
    add("release", jobs.release, "Claude: bài đạt kiểm cuối, chuyển chủ kênh duyệt", "story", "index")
    add("doi-nhac", short.change, "Claude: đổi nhạc nền của một truyện khi chủ kênh yêu cầu", "story", "file")
    add("short", short.make, "Claude: tạo bản YouTube Short có nhạc nền", "story", "index")
    add("posted", jobs.posted, "Claude: đã đăng sau khi chủ kênh đồng ý trong chat", "story", "index", "url")
    add("scheduled", jobs.scheduled, "Claude: TikTok hoặc YouTube sẽ tự đăng vào giờ đã hẹn", "story", "index", "platform", "when")
    add("stats", insight.record, "Claude: ghi số liệu một bài đã đăng (views=,likes=,comments=,shares=,saves=,watch=)", "story", "index", "platform", "metrics")
    add("insight", lambda: show(insight.analyse()), "Claude: phân tích lượt xem, đoán nguyên nhân, gợi ý (chạy 2 giờ một lần)")
    add("lock", ops.begin, "Claude: đánh dấu bắt đầu một lượt chạy (từ chối nếu đang có lượt khác)", "label")
    add("unlock", ops.end, "Claude: kết thúc lượt chạy")
    add("lock-hen", lambda: ops.begin("hen-gio", ops.POSTING), "Claude: bắt đầu phiên hẹn giờ đăng (chạy song song với lượt làm truyện)")
    add("unlock-hen", lambda: ops.end(ops.POSTING), "Claude: kết thúc phiên hẹn giờ đăng")
    add("thong-ke", lambda: show(ops.summary()), "đếm sự kiện 7 ngày qua: vẽ lại, cảnh báo, bài xuất, tỷ lệ vẽ lại")
    add("don-dep", lambda: show(ops.clean()), "xóa bản ảnh cũ, thư mục build, bảng soát và video cũ của bài đã đăng")
    add("frames", lambda name, index: show(cards.frames(name, int(index))), "tạo bảng 8 khung hình của video bài để soát", "story", "index")
    add("tha-seen", lambda platform: show(sorted(engage.seen(platform))), "các bình luận đã thả cảm xúc (tiktok hoặc youtube)", "platform")
    add("tha-xong", lambda platform, keys: show(engage.record(platform, keys.split(","))), "ghi các bình luận vừa thả cảm xúc; keys cách nhau bằng dấu phẩy", "platform", "keys")
    add("tha-key", lambda author, text: show(engage.key(author, text)), "mã của một bình luận (tác giả, nội dung)", "author", "text")
    add("tha", lambda: show(engage.summary()), "đếm số bình luận đã thả cảm xúc và hạn mức còn lại")
    add("xuat-web", lambda: show({"bai": len(web.export()["posts"])}), "ghi bao-cao.json cho trang báo cáo công khai (bao-cao.html)")
    add("dang-web", lambda: show(web.publish()), "xuất số liệu rồi ghi lên Supabase (trang báo cáo đọc từ đó)")
    add("ke-hoach", lambda: show(kehoach.status()), "kế hoạch kênh: ngày thứ mấy, giai đoạn, luật, ngách được phép, mục tiêu")
    add("theo-doi", lambda platform, count: show(kehoach.record_followers(platform, count)), "ghi số người theo dõi (tiktok hoặc youtube)", "platform", "count")
    add("plan", lambda: show(jobs.plan()), "Claude: chia giờ đăng xen kẽ cho các bài đã xong")
    add("phim", phim.add, "Claude: phim dài đã kiểm xong, xếp vào khung 19:00 (cần stories/<story>/phim-bai.json)", "story", "file")
    add("phim-hen", phim.scheduled, "Claude: phim dài đã hẹn giờ trên tiktok hoặc youtube (giờ ISO)", "story", "platform", "when")
    add("phim-dang", phim.posted, "Claude: ghi liên kết phim dài vừa đăng", "story", "url")
    add("youtube-login", youtube.login, "Chủ kênh: nối kênh YouTube một lần (mở trình duyệt để đồng ý)")
    add("youtube", lambda: show(youtube.run()), "Claude: tự tải mọi bài và phim đã xong lên YouTube, YouTube tự đăng đúng giờ")
    add("stuck", lambda reason: jobs.report(reason, True), "Claude: báo chủ kênh việc đang kẹt", "reason")
    args = parser.parse_args()
    STORIES.mkdir(exist_ok=True)
    args.run(args)


if __name__ == "__main__":
    try:
        main()
    except (StudioError, requests.RequestException) as error:
        # A request error can contain a signed link, so print only its type.
        print("Dừng: " + (str(error) if isinstance(error, StudioError) else type(error).__name__), file=sys.stderr)
        sys.exit(1)
