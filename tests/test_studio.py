import datetime as dt
import http.client
import io
import json
import os
import pathlib
import shutil
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest import mock

TEMPORARY = tempfile.TemporaryDirectory()
os.environ["STUDIO_STORIES_DIR"] = TEMPORARY.name

from studio import cards, codex, common, insight, jobs, ops, progress, research, review, schedule, short, story  # noqa: E402

SAMPLE = common.read_json(common.ROOT / "stories" / "ben-pha.json")
NICHE = {"label": "Bí ẩn đô thị", "ideas": ["chung cư"]}


def png(shade=90):
    data = io.BytesIO()
    cards.Image.new("RGB", (900, 1200), (shade, 95, 105)).save(data, "PNG")
    return data.getvalue()


class Case(unittest.TestCase):
    def setUp(self):
        for path in common.STORIES.iterdir():
            shutil.rmtree(path) if path.is_dir() else path.unlink()
        self.sample = json.loads(json.dumps(SAMPLE))
        self.save()

    def save(self):
        common.write_json(common.STORIES / "ben-pha.json", self.sample)


class Story(Case):
    def test_sample_is_valid_and_numbered_through(self):
        made = story.load("ben-pha")
        self.assertEqual([scene["n"] for post in made["posts"] for scene in post["scenes"]], list(range(1, 61)))
        self.assertTrue(made["posts"][-1]["caption"].split("\n")[0].endswith("/P.Cuối"))
        self.assertEqual([post["episode"] for post in made["posts"]], ["TẬP 1", "TẬP 2", "TẬP 3", "TẬP 4 · CUỐI"])

    def test_every_scene_repeats_the_locked_words(self):
        people = {person["id"]: person for person in SAMPLE["characters"]}
        for post in story.plan(SAMPLE)["posts"]:
            for scene in post["scenes"]:
                for name in scene["characters"]:
                    if name not in scene.get("changes", {}):
                        self.assertIn(story.describe(people[name]), scene["prompt"])

    def test_bad_story_is_reported(self):
        self.sample["posts"][0]["scenes"][0]["characters"] = ["la"]
        self.sample["posts"][0]["scenes"][3]["changes"] = {"ha19": ["không có", "x"]}
        self.assertEqual(len(story.check(self.sample)), 2)
        self.assertTrue(story.check(SAMPLE, ["Đừng xé vé cho khách không bóng"]))

    def test_every_chapter_is_named_and_the_cover_shows_it(self):
        made = story.load("ben-pha")
        self.assertEqual([post["chap"] for post in made["posts"]][:2], ["Tờ vé vàng", "Người ngồi trong quầy vé"])
        self.sample["posts"][1].pop("chap", None)
        self.sample["posts"][1]["arc"] = "Bài 2"
        self.assertTrue(any("tên chap" in problem for problem in story.check(self.sample)))
        self.sample["posts"][1]["chap"] = "Một cái tên rất dài vượt quá ba mươi ký tự cho phép"
        self.assertTrue(any("dài quá 30" in problem for problem in story.check(self.sample)))
        named, plain = (cards.cover_card((cards.WIDTH, cards.HEIGHT), "ĐỪNG ĐÁP LỜI", "ĐÁP", "TẬP 1", chap) for chap in ("Tờ vé vàng", ""))
        self.assertNotEqual(named.tobytes(), plain.tobytes())

    def test_broken_file_gives_a_clear_error(self):
        del self.sample["posts"][0]["scenes"][0]["location"]
        self.save()
        with self.assertRaises(common.StudioError):
            story.load("ben-pha")

    def test_changed_character_is_refused(self):
        story.load("ben-pha")
        self.sample["characters"][0]["hair"] = "short red hair"
        self.save()
        with self.assertRaises(common.StudioError):
            story.load("ben-pha")


class Line(Case):
    """Runs the queue the way Claude does, with Codex replaced by a stand-in."""

    def setUp(self):
        super().setUp()
        self.limits, self.calls, self.problem = {**jobs.LIMITS, "images_per_day": 1000, "posts_waiting": 4}, [], None
        board = common.STORIES / "mau.jpg"
        cards.Image.new("RGB", (60, 60)).save(board)
        for patch in (mock.patch.object(jobs, "LIMITS", self.limits), mock.patch.object(research, "best_niche", return_value=NICHE),
                      mock.patch.object(story, "video"), mock.patch.object(codex, "style_board", return_value=board),
                      mock.patch.object(codex, "draw", side_effect=self.fake)):
            patch.start()
            self.addCleanup(patch.stop)

    def fake(self, brief, references, target, started):
        if self.problem:
            raise self.problem
        started("t")
        self.calls.append((target.stem, brief, [pathlib.Path(path).stem for path in references]))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(png())

    def drawn(self):
        return [call[0] for call in self.calls]

    def draw(self):
        made = story.load("ben-pha")
        for file in jobs.to_draw(made, jobs.state("ben-pha")):
            if jobs.drawn_today() < self.limits["images_per_day"]:
                jobs.make("ben-pha", made, file)

    def step(self, job):
        if job["do"] == "ve":
            self.draw()
        elif job["do"] == "soat":
            self.assertTrue(all(pathlib.Path(path).is_file() for path in job["pictures"]))
            for item in job["files"]:
                self.assertTrue(item["must_show"])
                jobs.approve(job["story"], item["file"])
        elif job["do"] == "kiem-cuoi":
            self.assertTrue(pathlib.Path(job["picture"]).is_file())
            jobs.release(job["story"], job["index"])

    def run_until(self, *stops):
        for _ in range(400):
            job = jobs.next_job()
            if job["do"] in stops:
                return job
            self.step(job)
        self.fail("hàng việc không dừng")

    def test_whole_story_reaches_review_and_each_picture_is_drawn_once(self):
        job = self.run_until("dung", "viet")
        self.assertIn("4 bài", job["reason"])
        self.assertEqual(len(self.calls), len(set(self.drawn())))
        self.assertEqual(len(self.calls), 7 + 7 + 1 + 60 + 12)
        slides = sorted(path.name for path in (common.STORIES / "ben-pha" / "bai-1").glob("[0-9]*.jpg"))
        self.assertEqual((len(slides), slides[0], slides[-1]), (16, "01.jpg", "16.jpg"))
        self.assertEqual({post["status"] for post in jobs.overview()["posts"]}, {"cho-duyet"})

    def test_designs_come_first_and_every_picture_gets_the_sample_style(self):
        self.run_until("dung")
        first = self.drawn()[:14]
        self.assertTrue(all(name.startswith(("nv-", "bc-")) for name in first))
        self.assertLess(first.index("nv-ha"), first.index("nv-ha19"))
        for name, brief, references in self.calls:
            if not name.startswith("dong-"):
                self.assertEqual(references[0], "mau")
                self.assertIn("STYLE BOARD", brief)
        scene = next(call for call in self.calls if call[0] == "canh-02")
        self.assertTrue(all(len(references) <= 5 for _, _, references in self.calls))
        crowd = next(call for call in self.calls if call[0] == "canh-14")
        self.assertEqual(crowd[2], ["mau", "nv-soatve", "nv-camden", "doi-canh-14", "bc-benpha"])
        self.assertIn("Attached image 5 is the locked design of the location", crowd[1])
        self.assertEqual(scene[2], ["mau", "nv-ha19", "nv-soatve", "bc-duoinuoc"])

    def test_no_scene_before_designs_are_locked_and_no_change_after(self):
        self.step(jobs.next_job())
        self.assertFalse([file for file in jobs.to_draw(story.load("ben-pha"), jobs.state("ben-pha")) if file.startswith("canh-")])
        while not jobs.state("ben-pha").get("locked"):
            self.step(jobs.next_job())
        with self.assertRaises(common.StudioError):
            jobs.redo("ben-pha", "nv-ha", "đổi mặt", by_owner=True)
        (common.STORIES / "ben-pha" / "images" / "nv-ha.png").write_bytes(png(10))
        with self.assertRaises(common.StudioError):
            story.locked_picture(common.STORIES / "ben-pha", "nv-ha")

    def test_owner_sees_nothing_claude_has_not_passed(self):
        self.run_until("kiem-cuoi")
        self.assertEqual({post["status"] for post in jobs.overview()["posts"]}, {"dang-lam"})
        with self.assertRaises(common.StudioError):
            jobs.decide("ben-pha", 1, "duyet")

    def test_posted_needs_the_final_check_and_a_real_link(self):
        link = "https://www.tiktok.com/@a.b/photo/123"
        self.run_until("kiem-cuoi")
        with self.assertRaises(common.StudioError):
            jobs.posted("ben-pha", 1, link)
        jobs.release("ben-pha", 1)
        with self.assertRaises(common.StudioError):
            jobs.posted("ben-pha", 1, "https://evil.example/photo/1")
        short_link = "https://youtube.com/shorts/abcDEF12_-x"
        jobs.posted("ben-pha", 1, short_link)  # YouTube first: the post still waits for TikTok
        self.assertEqual(jobs.state("ben-pha")["posts"]["1"]["status"], "cho-duyet")
        jobs.posted("ben-pha", 1, link)
        saved = jobs.state("ben-pha")["posts"]["1"]
        self.assertEqual((saved["status"], saved["url"], saved["youtube_url"]), ("da-dang", link, short_link))
        for again in (link, short_link):
            with self.assertRaises(common.StudioError):
                jobs.posted("ben-pha", 1, again)

    def test_scheduled_post_waits_for_its_hour(self):
        with common.edit_json(jobs.state_path("ben-pha")) as data:
            data["posts"] = {"2": {"status": "cho-duyet"}}
        with self.assertRaises(common.StudioError):
            jobs.scheduled("ben-pha", 2, "tiktok", "2020-01-01T20:00:00+07:00")
        for platform in ("tiktok", "youtube"):
            jobs.scheduled("ben-pha", 2, platform, "2099-01-01T20:00:00+07:00")
            with self.assertRaises(common.StudioError):
                jobs.scheduled("ben-pha", 2, platform, "2099-01-02T20:00:00+07:00")
        self.assertEqual(jobs.overview()["posts"][1]["status"], "da-hen")
        jobs.posted("ben-pha", 2, "https://www.tiktok.com/@a.b/photo/123")
        self.assertEqual(jobs.state("ben-pha")["posts"]["2"]["status"], "da-dang")

    def test_plan_hands_out_daily_slots_and_no_longer_holds_warnings(self):
        made = story.load("ben-pha")
        flagged = jobs.post_files(made, 3)[-1]
        with common.edit_json(jobs.state_path("ben-pha")) as data:
            data["posts"] = {"1": {"status": "da-dang"}, "2": {"status": "cho-duyet"}, "3": {"status": "cho-duyet"}}
            data.setdefault("files", {}).setdefault(flagged, {})["flag"] = "chi tiết bị chữ che"
        result = jobs.plan()
        self.assertEqual([(item["story"], item["index"]) for item in result["plan"]], [("ben-pha", 2), ("ben-pha", 3)])
        self.assertEqual(result["held"], [])
        slot = common.parse_time(result["plan"][0]["tiktok"])
        self.assertIn(f"{slot:%H:%M}", schedule.RULES["daily_times"])
        self.assertEqual(common.parse_time(result["plan"][0]["youtube"]) - slot, dt.timedelta(minutes=schedule.RULES["youtube_after_minutes"]))

    def test_insight_judges_posted_video_and_guesses_causes(self):
        posted = (common.now() - dt.timedelta(hours=8)).isoformat()
        with common.edit_json(jobs.state_path("ben-pha")) as data:
            data["posts"] = {"1": {"status": "da-dang", "posted_at": posted, "url": "x"}}
        with self.assertRaises(common.StudioError):
            insight.record("ben-pha", 1, "tiktok", "likes=3")
        with self.assertRaises(common.StudioError):
            insight.record("ben-pha", 1, "facebook", "views=3")
        insight.record("ben-pha", 1, "tiktok", "views=40,likes=1,comments=0,shares=0,saves=0")
        report = insight.analyse()
        item = report["items"][0]
        self.assertEqual((item["story"], item["index"], item["platform"]), ("ben-pha", 1, "tiktok"))
        self.assertEqual(item["views"], 40)
        self.assertIn(item["verdict"], ("yeu", "qua-som"))
        self.assertTrue(report["suggestions"])
        self.assertEqual(jobs.overview()["insight"]["at"], report["at"])
        self.assertEqual(jobs.overview()["posts"][0]["views"], 40)
        self.assertEqual(insight.analyse()["changed"], False)   # nothing moved: the report is not repeated
        insight.record("ben-pha", 1, "tiktok", "views=45")
        self.assertEqual(insight.analyse()["changed"], False)   # +5 views is noise
        insight.record("ben-pha", 1, "tiktok", "views=400,likes=40")
        again = insight.analyse()
        self.assertTrue(again["changed"])
        self.assertEqual(again["items"][0]["views"], 400)

    def test_progress_announces_each_milestone_once(self):
        self.assertEqual(progress.news()["news"], [])   # the first look only learns where things stand
        files = jobs.post_files(story.load("ben-pha"), 1)
        with common.edit_json(jobs.state_path("ben-pha")) as data:
            data["locked"] = common.now().isoformat()
            for file in files[:len(files) * 3 // 5]:
                data.setdefault("files", {}).setdefault(file, {})["ok"] = True
            data["posts"] = {"1": {"status": "cho-duyet"}}
        lines = progress.news()["news"]
        self.assertTrue(any("đã khóa" in line for line in lines))
        self.assertTrue(any("Bài 1: đã soát đạt 50% ảnh" in line for line in lines))
        self.assertTrue(any("đã qua kiểm cuối" in line for line in lines))
        self.assertEqual(progress.news()["news"], [])   # nothing new, so nothing is repeated
        self.assertEqual(len(progress.latest()), len(lines))

    def test_no_daily_picture_limit_when_it_is_null(self):
        self.limits["images_per_day"] = 0
        self.assertFalse(jobs.day_full(500))
        self.limits["images_per_day"] = None
        self.assertFalse(jobs.day_full(500))
        self.limits["images_per_day"] = 3
        self.assertTrue(jobs.day_full(3))

    def test_one_run_at_a_time_and_a_log_that_counts(self):
        ops.begin("thử")
        with self.assertRaises(common.StudioError):
            ops.begin("chen")
        ops.note("redo", "x/y")
        ops.note("ve", "x/y")
        ops.note("ve", "x/z")
        ops.end()
        ops.begin("sau")   # released, so a new run may start
        ops.end()
        report = ops.summary()
        self.assertEqual((report["total"]["ve"], report["total"]["redo"], report["redo_rate"]), (2, 1, 0.5))

    def test_clean_removes_old_versions_but_keeps_a_build_in_use(self):
        folder = common.STORIES / "ben-pha"
        (folder / "images" / "cu").mkdir(parents=True, exist_ok=True)
        (folder / "images" / "cu" / "a.png").write_bytes(b"x" * 1000)
        (folder / "build").mkdir(exist_ok=True)
        (folder / "build" / "busy.jpg").write_bytes(b"x")
        (folder / "soat.jpg").write_bytes(b"x")
        with common.edit_json(jobs.state_path("ben-pha")) as data:
            data.setdefault("posts", {})
        result = ops.clean()
        self.assertFalse((folder / "images" / "cu").exists() or (folder / "soat.jpg").exists())
        self.assertTrue((folder / "build" / "busy.jpg").exists())
        self.assertGreaterEqual(len(result["removed"]), 2)

    def test_frames_sheet_from_a_video(self):
        folder = common.STORIES / "ben-pha" / "bai-1"
        folder.mkdir(parents=True, exist_ok=True)
        cards.ffmpeg("-f", "lavfi", "-i", "color=c=blue:s=64x96:d=3:r=10", "-pix_fmt", "yuv420p", folder / "video.mp4")
        result = cards.frames("ben-pha", 1)
        self.assertTrue((common.STORIES / result["file"]).is_file())
        self.assertGreater(result["seconds"], 2)

    def test_every_episode_keeps_the_first_sound(self):
        first, other = common.STORIES / "a.mp3", common.STORIES / "b.mp3"
        first.write_bytes(b"a")
        other.write_bytes(b"b")
        data = {}
        short.lock_sound("ben-pha", first, data)
        short.lock_sound("ben-pha", first, data)
        with self.assertRaises(common.StudioError):
            short.lock_sound("ben-pha", other, data)

    def test_short_has_sound_and_fits_the_upload_limit(self):
        folder = common.STORIES / "ben-pha" / "bai-1"
        folder.mkdir(parents=True)
        cards.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=1080x1920:r=30:d=5", "-pix_fmt", "yuv420p", folder / "video.mp4")
        with self.assertRaises(common.StudioError):
            short.make("ben-pha", 1)
        with common.edit_json(jobs.state_path("ben-pha")) as data:
            data["posts"] = {"1": {"status": "cho-duyet"}}
        short.make("ben-pha", 1)
        self.assertLess((folder / "short.mp4").stat().st_size, short.LIMIT)
        loud = cards.ffmpeg("-i", folder / "short.mp4", "-af", "volumedetect", "-vn", "-f", "null", "-", capture=True)
        self.assertGreater(float(loud.split("mean_volume:")[1].split()[0]), -35)
        self.assertLessEqual(len((folder / "short.txt").read_text(encoding="utf-8").split("\n")[0]), 100)

    def test_new_story_only_when_the_owner_has_caught_up(self):
        self.run_until("dung")
        for index in range(1, 5):
            jobs.decide("ben-pha", index, "duyet")
        self.assertEqual(jobs.next_job()["do"], "dung")
        slots = [post["slot"] for post in jobs.overview()["posts"]]
        self.assertEqual((slots, len(set(slots))), (sorted(slots), 4))
        jobs.decide("ben-pha", 1, "da-dang")
        self.assertEqual(jobs.next_job()["do"], "viet")

    def test_interrupted_run_keeps_the_finished_picture(self):
        with common.edit_json(jobs.state_path("ben-pha")) as data:
            data["files"] = {"nv-ha": {"thread": "cu"}}
        with mock.patch.object(codex, "collect", return_value=True):
            jobs.make("ben-pha", story.load("ben-pha"), "nv-ha")
        self.assertEqual(self.calls, [])
        self.assertTrue(jobs.state("ben-pha")["files"]["nv-ha"]["done"])

    def test_daily_limit_stops_drawing(self):
        self.limits["images_per_day"] = 2
        self.assertEqual(self.run_until("dung", "viet")["reason"][:6], "Đã đủ ")
        self.assertEqual(len(self.calls), 2)

    def test_refused_picture_stops_and_tells_the_owner(self):
        self.problem = common.StudioError("nội dung bị chặn")
        for _ in range(2):
            jobs.make("ben-pha", story.load("ben-pha"), "nv-ha")
        job = jobs.next_job()
        self.assertEqual((job["do"], job["stuck"]), ("dung", True))
        self.problem = None
        jobs.redo("ben-pha", "nv-ha", "softer wording")
        jobs.make("ben-pha", story.load("ben-pha"), "nv-ha")
        self.assertIn("softer wording", self.calls[0][1])

    def test_used_up_plan_is_not_counted_as_a_bad_picture(self):
        self.problem = codex.Busy("usage limit")
        with self.assertRaises(codex.Busy):
            jobs.make("ben-pha", story.load("ben-pha"), "nv-ha")
        self.assertNotIn("failed", jobs.state("ben-pha")["files"].get("nv-ha", {}))

    def test_background_drawer_works_beside_the_queue_and_stops_when_the_plan_is_used_up(self):
        def used_up(*args):
            self.fake(*args)
            return 95.0
        with mock.patch.object(codex, "draw", side_effect=used_up):
            jobs.draw()
        self.assertTrue(1 <= len(self.calls) <= jobs.CODEX["parallel"])
        self.assertFalse(jobs.drawing())
        self.assertIn("95%", jobs.overview()["status"]["text"])

    def test_owner_redo_returns_only_that_post(self):
        self.run_until("dung")
        self.calls.clear()
        jobs.redo("ben-pha", "canh-06", "fix hand", by_owner=True)
        self.assertEqual([post["status"] for post in jobs.overview()["posts"]], ["dang-lam"] + ["cho-duyet"] * 3)
        self.run_until("dung")
        self.assertEqual(self.drawn(), ["canh-06", "dong-06"])

    def test_faulty_picture_passes_only_with_a_warning_after_the_redraws(self):
        self.run_until("dung")
        for _ in range(jobs.LIMITS["auto_redo_per_image"]):
            with self.assertRaises(common.StudioError):
                jobs.flag("ben-pha", "canh-07", "tay lỗi")
            jobs.redo("ben-pha", "canh-07", "fix hand")
            jobs.make("ben-pha", story.load("ben-pha"), "canh-07")
        with self.assertRaises(common.StudioError):
            jobs.redo("ben-pha", "canh-07", "fix hand")
        jobs.flag("ben-pha", "canh-07", "tay lỗi")
        self.assertEqual(jobs.overview()["posts"][0]["flags"], [["canh-07", "tay lỗi"]])


class Review(Case):
    def setUp(self):
        super().setUp()
        with common.edit_json(jobs.state_path("ben-pha")) as data:
            data["posts"] = {"1": {"status": "cho-duyet", "ready_at": "x"}}
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), review.Page)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def ask(self, method, path, body=None, **headers):
        link = http.client.HTTPConnection("127.0.0.1", self.server.server_port)
        link.request(method, path, body=json.dumps(body) if body else None, headers=headers)
        answer = link.getresponse()
        answer.body = answer.read()
        link.close()
        return answer

    def test_approve_needs_the_page_token(self):
        body = {"story": "ben-pha", "index": 1, "action": "duyet"}
        self.assertEqual(self.ask("POST", "/api/do", body).status, 403)
        self.assertEqual(self.ask("POST", "/api/do", body, **{"X-Studio": review.TOKEN}).status, 200)
        self.assertEqual(jobs.state("ben-pha")["posts"]["1"]["status"], "da-duyet")
        self.assertEqual(self.ask("POST", "/api/do", body, **{"X-Studio": review.TOKEN}).status, 400)

    def test_no_files_outside_stories_and_no_other_host(self):
        self.assertEqual(self.ask("GET", "/files/../studio.config.json").status, 404)
        self.assertEqual(self.ask("GET", "/files/ben-pha/state.json").status, 404)
        self.assertEqual(self.ask("GET", "/api/posts", Host="evil.example").status, 403)
        self.assertEqual(self.ask("GET", "/api/posts").status, 200)


class Choices(unittest.TestCase):
    def test_new_niche_is_not_scored_as_unwatched(self):
        row = lambda key, reference, suggest: {"id": key, "signals": {"own": 0, "reference": reference, "suggest": suggest}}
        ranked = research.rank([row("cu", 10000, 18), row("moi", 0, 18)])
        self.assertGreater(min(item["score"] for item in ranked), 90)

    def test_own_results_move_a_niche_up(self):
        rows = [{"id": "a", "label": "A", "signals": {"own": 0, "reference": 5000, "suggest": 10}},
                {"id": "b", "label": "B", "signals": {"own": 0, "reference": 5000, "suggest": 10}}]
        rows[1]["signals"]["own"] = 80000
        ranked = research.rank(rows)
        self.assertEqual((ranked[0]["id"], ranked[0]["confidence"]), ("b", "khá"))

    def test_reactions_are_remembered_and_capped(self):
        from studio import engage
        a, b = engage.key("An", "Hay quá!"), engage.key(" an ", "hay  quá!")
        self.assertEqual(a, b)
        self.assertEqual(engage.record("tiktok", [a])["added"], 1)
        self.assertEqual(engage.record("tiktok", [a])["added"], 0)
        self.assertIn(a, engage.seen("tiktok"))
        self.assertNotIn(a, engage.seen("youtube"))
        with self.assertRaises(common.StudioError):
            engage.record("facebook", [a])
        self.assertLessEqual(engage.budget(), engage.LIMITS["per_run"])

    def test_plan_explores_the_least_tried_niche_then_drops_weak_ones(self):
        from studio import kehoach
        row = lambda stories, views=(): {"stories": stories, "posts": 0, "posted": len(views), "views": list(views)}
        rows = {"A": row(4), "B": row(1), "C": row(2), "D": row(4)}
        with mock.patch.object(kehoach, "niches", return_value=rows), mock.patch.object(kehoach, "phase", return_value=kehoach.PLAN["phases"][0]):
            self.assertEqual(kehoach.allowed(), ["B"])
        rows = {"A": row(6, [900] * 5), "B": row(6, [100] * 5), "C": row(6, [800] * 5)}
        with mock.patch.object(kehoach, "niches", return_value=rows), mock.patch.object(kehoach, "phase", return_value=kehoach.PLAN["phases"][1]):
            self.assertEqual(kehoach.allowed(), ["A", "C"])
        with mock.patch.object(kehoach, "niches", return_value={"A": row(6), "B": row(6)}), mock.patch.object(kehoach, "phase", return_value=kehoach.PLAN["phases"][1]):
            self.assertEqual(kehoach.allowed(), ["A", "B"])   # no numbers yet: nothing is dropped

    def test_plan_status_has_a_phase_and_followers_are_kept(self):
        from studio import kehoach
        kehoach.record_followers("youtube", 5)
        result = kehoach.status()
        self.assertEqual(result["followers"]["youtube"], 5)
        self.assertTrue(result["phase"])
        with self.assertRaises(common.StudioError):
            kehoach.record_followers("facebook", 1)

    def test_fixed_daily_slots(self):
        self.assertEqual(schedule.run([1, 2])["chosen"], schedule.RULES["daily_times"])

    def test_next_slots_are_in_the_future_and_distinct(self):
        slots = schedule.next_slots(["11:30", "20:00"], 5)
        self.assertEqual((len(set(slots)), slots), (5, sorted(slots)))
        self.assertGreater(common.parse_time(slots[0]), common.now())


if __name__ == "__main__":
    unittest.main()
