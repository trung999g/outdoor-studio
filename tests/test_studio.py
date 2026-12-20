import contextlib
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

from studio import cards, codex, common, insight, jobs, ops, phim, progress, quay, research, review, schedule, short, story, voice, youtube  # noqa: E402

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

    def test_a_scene_without_characters_asks_for_no_people(self):
        self.sample["posts"][0]["scenes"][0]["characters"] = []
        first, second = story.plan(self.sample)["posts"][0]["scenes"][:2]
        self.assertIn("no people at all", first["prompt"])
        self.assertNotIn("no people at all", second["prompt"])

    def test_bad_story_is_reported(self):
        self.sample["posts"][0]["scenes"][0]["characters"] = ["la"]
        self.sample["posts"][0]["scenes"][3]["changes"] = {"ha19": ["không có", "x"]}
        self.assertEqual(len(story.check(self.sample)), 2)
        self.assertTrue(story.check(SAMPLE, ["Đừng xé vé cho khách không bóng"]))

    def test_a_story_about_real_events_needs_sources_and_names_them(self):
        self.sample["niche"] = next(iter(story.FACTUAL))
        self.assertTrue(any("nguồn" in problem for problem in story.check(self.sample)))
        self.sample["sources"] = [{"name": "VOV", "url": "https://vov.vn/a"}] * 3
        self.assertTrue(any("nguồn" in problem for problem in story.check(self.sample)))  # the same page three times
        self.sample["sources"] = [{"name": name, "url": f"https://{name}.vn"} for name in ("vov", "plo", "viettimes")]
        self.assertEqual(story.check(self.sample), [])
        made = story.plan(self.sample)
        self.assertIn("vov, plo, viettimes", made["posts"][0]["caption"])
        self.assertIn("vov, plo, viettimes", short.words(made, made["posts"][0], 1, "")[1])
        self.assertNotIn("#truyenma", made["posts"][0]["caption"])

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


class CodexCall(unittest.TestCase):
    def test_a_call_carries_the_pictures_and_nothing_it_does_not_need(self):
        with mock.patch.object(codex, "program", return_value="codex"):
            call = codex.command("work", ["a.png", "b.png"])
        self.assertEqual(call[-6:], ["-i", "a.png", "-i", "b.png", "--", "-"])  # without "--" the dash is read as a third picture
        self.assertIn("project_doc_max_bytes=0", call)
        self.assertNotIn("image_generation", call)
        self.assertEqual(call[call.index("-m") + 1], common.CONFIG["codex"]["model"])
        self.assertTrue((common.ROOT / "data" / "codex-ve.md").is_file())

    def test_scenes_and_movement_have_their_own_model(self):
        with mock.patch.object(codex, "program", return_value="codex"):
            scene, moving = codex.command("work", []), codex.command("work", [], video=True)
        self.assertEqual((scene[scene.index("-m") + 1], moving[moving.index("-m") + 1]), ("gpt-6.2-astra", "gpt-6.3-astra"))
        self.assertIn('model_reasoning_effort="medium"', scene)
        self.assertIn('model_reasoning_effort="xhigh"', moving)


class Film(Case):
    """Stories filmed as `chuyen_dong: "phim"`, and the narration every new post carries."""

    def film(self):
        self.sample["chuyen_dong"] = "phim"
        for post in self.sample["posts"]:
            post.pop("khung_dong", None)
            for scene in post["scenes"]:
                scene["motion"] = ["his right hand closes around the wheel", "he turns his head to the left"]

    def test_every_scene_of_a_film_needs_several_poses(self):
        self.film()
        self.assertEqual(story.check(self.sample), [])
        made = story.plan(self.sample)
        post = made["posts"][0]
        self.assertEqual(len(story.moving(post)), len(post["scenes"]))
        self.assertIn("next key pose", story.later(post["scenes"][0])[0]["prompt"])
        self.assertIn("fills the whole picture", post["scenes"][0]["prompt"])
        self.sample["posts"][0]["scenes"][4]["motion"] = "his right hand closes around the wheel"
        self.assertTrue(any("cảnh 5" in problem and "phim" in problem for problem in story.check(self.sample)))

    def test_frames_between_two_poses_really_move(self):
        import numpy as np
        from studio import motion
        first, second = (np.full((240, 180, 3), 60, np.uint8) for _ in range(2))
        texture = np.random.default_rng(1).integers(90, 250, (60, 60, 3), np.uint8)
        texture = np.asarray(cards.Image.fromarray(texture).resize((8, 8)).resize((60, 60)))
        first[90:150, 40:100], second[90:150, 60:120] = texture, texture
        made = list(motion.frames([first, second], 31))
        self.assertEqual(len(made), 31)
        bright = lambda frame: float((np.arange(180) * (frame[90:150].mean(axis=2) > 80).sum(axis=0)).sum() / (frame[90:150].mean(axis=2) > 80).sum())
        self.assertLess(bright(made[0]) + 5, bright(made[15]))
        self.assertLess(bright(made[15]) + 5, bright(made[30]))

    def test_subtitles_keep_every_word_in_order(self):
        for text in (scene["voiceover"] for post in SAMPLE["posts"] for scene in post["scenes"]):
            parts = cards.subtitles(text)
            self.assertEqual(" ".join(parts).split(), text.split())
            self.assertLessEqual(max(len(part.split()) for part in parts), 12)

    def test_pictures_follow_the_voice_even_when_a_number_is_heard_as_digits(self):
        heard = [{"w": word, "s": at, "e": at + .3} for word, at in (("Kho", 0.1), ("rộng", 0.5), ("24", 1.0), ("cây", 2.0), ("số.", 2.4), ("Rồi", 4.0), ("nó", 4.4), ("nổ", 4.8), ("giữa", 5.1), ("đêm", 5.5), ("ấy", 5.9))]
        first, second = voice.place(["Kho rộng hai bốn cây số.", "Rồi nó nổ giữa đêm ấy."], heard, 6.5)
        self.assertEqual(first["start"], 0)
        self.assertAlmostEqual(second["start"], 3.8)
        self.assertEqual(len(first["words"]), 6)
        self.assertEqual(first["words"], sorted(first["words"]))
        self.assertAlmostEqual(first["seconds"] + second["seconds"], 6.5 + voice.TAIL)
        with self.assertRaises(common.StudioError):
            voice.place(["Một câu hoàn toàn khác hẳn."], heard, 6.5)


class SceneClips(Case):
    """Codex turns a drawn scene into a video clip; here Codex is replaced by a stand-in that writes a test video."""

    def setUp(self):
        super().setUp()
        images = common.STORIES / "ben-pha" / "images"
        images.mkdir(parents=True)
        self.made = story.load("ben-pha")
        self.file = self.made["posts"][0]["scenes"][0]["file"]
        scene = self.made["posts"][0]["scenes"][0]
        for name in (self.file, f"bc-{scene['location']}", *(f"nv-{person}" for person in scene["characters"])):
            cards.Image.new("RGB", (900, 1200), (90, 95, 105)).save(images / f"{name}.png")

    def fake_codex(self, work, pictures, minutes):
        cards.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=540x720:r=24:d=6", "-pix_fmt", "yuv420p", work / "shot.mp4")

    def test_brief_names_the_scene_and_the_pictures(self):
        work, pictures, length = quay.prepare("ben-pha", self.made, self.file)
        text = (work / "de-bai.md").read_text(encoding="utf-8")
        self.assertEqual((pictures[0], "background.png" in pictures, length), ("scene.png", True, 5))
        scene = self.made["posts"][0]["scenes"][0]
        self.assertIn(scene["title"], text)
        self.assertIn("flat-footed", text)

    def test_clip_is_made_checked_and_stored_for_the_build(self):
        with mock.patch.object(quay, "run_codex", side_effect=self.fake_codex), mock.patch.object(quay, "window", return_value=(10.0, 0)):
            quay.make("ben-pha", self.file)
        self.assertTrue(quay.clip_path("ben-pha", self.file).is_file())
        self.assertNotIn(self.file, quay.pending("ben-pha", self.made))

    def test_missing_moments_are_given_up_only_when_codex_has_nothing_left(self):
        with mock.patch.object(quay, "window", return_value=(10.0, 0)), mock.patch.object(codex, "homes", return_value=[codex.HOME]):
            with self.assertRaises(common.StudioError):
                jobs.skip_moments("ben-pha")
        with mock.patch.object(quay, "window", return_value=(99.0, 0)):
            skipped = jobs.skip_moments("ben-pha")
        self.assertTrue(skipped and all(file.startswith("dong-") for file in skipped))
        self.assertTrue(all(jobs.state("ben-pha")["files"][file]["failed"] == jobs.SKIPPED for file in skipped))
        with mock.patch.object(quay, "window", return_value=(10.0, 0)):
            self.assertEqual(jobs.skip_moments("ben-pha", undo=True), skipped)

    def test_only_the_chosen_scenes_get_a_video(self):
        self.made["phim_chinh"] = [self.file]
        self.assertEqual(quay.pending("ben-pha", self.made), [self.file])
        self.made["phim_chinh"] = []
        chosen = quay.chosen(self.made)
        self.assertLessEqual(len(chosen), 3 * len(self.made["posts"]))

    def test_a_new_story_without_voices_does_not_pass_the_check(self):
        data = json.loads(json.dumps(SAMPLE))
        data["series"] = "truyen-moi"
        problems = story.check(data)
        self.assertTrue(any("giong" in problem for problem in problems))

    def test_a_scene_being_made_is_not_started_twice(self):
        work, _, _ = quay.prepare("ben-pha", self.made, self.file)
        (work / ".dang-lam").write_text("0")
        with mock.patch.object(quay, "run_codex") as run, mock.patch.object(quay, "window", return_value=(10.0, 0)):
            with self.assertRaises(common.StudioError):
                quay.make("ben-pha", self.file)
        run.assert_not_called()

    def test_nothing_is_started_when_the_five_hour_allowance_is_nearly_used(self):
        with mock.patch.object(quay, "window", return_value=(95.0, 0)), mock.patch.object(quay, "run_codex") as run:
            with self.assertRaises(codex.Busy):
                quay.make("ben-pha", self.file)
        run.assert_not_called()

    def test_wrong_size_video_is_refused(self):
        def wrong(work, pictures, minutes):
            cards.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=720x720:r=24:d=6", "-pix_fmt", "yuv420p", work / "shot.mp4")
        with mock.patch.object(quay, "run_codex", side_effect=wrong), mock.patch.object(quay, "window", return_value=(10.0, 0)):
            with self.assertRaises(common.StudioError):
                quay.make("ben-pha", self.file)
        self.assertFalse(quay.clip_path("ben-pha", self.file).is_file())


class Workspaces(Case):
    def test_next_workspace_takes_over_and_busy_only_when_all_are_empty(self):
        first, second, used = common.STORIES / "a", common.STORIES / "b", []

        def run(home, *_):
            used.append(home)
            if home in spent:
                raise codex.Busy("out of credits")
            return 5.0

        with mock.patch.object(codex, "homes", return_value=[first, second]), mock.patch.object(codex, "run_once", side_effect=run), mock.patch.dict(codex.EMPTY, clear=True):
            spent = {first}
            self.assertEqual((codex.draw("", [], None), codex.draw("", [], None)), (5.0, 5.0))
            self.assertEqual(used, [first, second, second])
            spent = {first, second}
            for _ in range(2):
                with self.assertRaises(codex.Busy):
                    codex.draw("", [], None)

    def test_only_signed_in_folders_count(self):
        with mock.patch.dict(common.CONFIG["codex"], {"other_homes": [str(common.STORIES / "chua-dang-nhap")]}):
            self.assertEqual(codex.homes(), [codex.HOME])


class Line(Case):
    """Runs the queue the way Claude does, with Codex replaced by a stand-in."""

    def setUp(self):
        super().setUp()
        self.limits, self.calls, self.problem = {**jobs.LIMITS, "images_per_day": 1000, "posts_waiting": 4}, [], None
        board = common.STORIES / "mau.jpg"
        cards.Image.new("RGB", (60, 60)).save(board)
        for patch in (mock.patch.object(jobs, "LIMITS", self.limits), mock.patch.object(research, "best_niche", return_value=NICHE),
                      mock.patch.object(story, "video"), mock.patch.object(voice, "wanted", return_value=False), mock.patch.object(codex, "style_board", return_value=board),
                      mock.patch.object(codex, "draw", side_effect=self.fake)):
            patch.start()
            self.addCleanup(patch.stop)

    def fake(self, brief, references, target, started, video=False):
        self.assertEqual(video, target.stem.startswith("dong-"))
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

    def at(self, clock):
        moment = common.parse_time(f"2099-01-05T{clock}:00+07:00")
        return [mock.patch.object(module, "now", return_value=moment) for module in (jobs, schedule, phim, ops)]

    def run_at(self, clock, action):
        with contextlib.ExitStack() as stack:
            for patch in self.at(clock):
                stack.enter_context(patch)
            return action()

    def test_plan_leaves_time_to_upload_and_finishes_a_missing_youtube(self):
        with common.edit_json(jobs.state_path("ben-pha")) as data:
            data["posts"] = {"1": {"status": "cho-duyet"}}
        self.assertEqual(self.run_at("10:30", jobs.plan)["plan"][0]["tiktok"][11:16], "11:30")
        plan = self.run_at("11:10", jobs.plan)["plan"][0]  # 20 minutes is too close for the platforms
        self.assertEqual((plan["tiktok"][11:16], plan["youtube"][11:16]), ("15:00", "16:30"))
        self.run_at("11:10", lambda: jobs.scheduled("ben-pha", 1, "tiktok", plan["tiktok"]))
        left = self.run_at("11:20", jobs.plan)
        self.assertEqual((left["plan"], left["youtube_left"][0]["index"], left["youtube_left"][0]["youtube"][11:16]), ([], 1, "16:30"))
        self.assertEqual(self.run_at("17:00", jobs.plan)["youtube_left"][0]["youtube"][11:16], "20:30")
        self.run_at("11:20", lambda: jobs.scheduled("ben-pha", 1, "youtube", plan["youtube"]))
        self.assertEqual(self.run_at("11:30", jobs.plan)["youtube_left"], [])

    def test_film_takes_the_film_hour_and_bad_words_are_refused(self):
        folder, clip = common.STORIES / "ben-pha", common.STORIES / "phim.mp4"
        folder.mkdir(exist_ok=True)
        clip.write_bytes(b"x")
        words = {"tiktok": {"text": "Đừng trả lời"}, "youtube": {"title": "Máy 13", "text": "Mở đầu\n0:00 Một\n1:58 Hai"}}
        common.write_json(folder / "phim-bai.json", {**words, "tiktok": {"text": "Hình do AI tạo"}})
        with mock.patch.object(cards, "inspect", return_value=(480, (cards.WIDTH, cards.HEIGHT))):
            with self.assertRaises(common.StudioError):
                phim.add("ben-pha", clip)
            common.write_json(folder / "phim-bai.json", words)
            phim.add("ben-pha", clip)
        with common.edit_json(jobs.state_path("ben-pha")) as data:
            data["posts"] = {"1": {"status": "cho-duyet"}}
        plan = self.run_at("18:00", jobs.plan)
        self.assertEqual((plan["films"][0]["tiktok"][11:16], plan["plan"][0]["tiktok"][11:16]), ("19:00", "21:30"))
        self.run_at("18:05", lambda: phim.scheduled("ben-pha", "tiktok", plan["films"][0]["tiktok"]))
        after = self.run_at("18:10", jobs.plan)
        self.assertEqual((after["films"][0]["left"], after["films"][0]["youtube"][11:16]), (["youtube"], "20:30"))
        self.run_at("19:10", lambda: phim.posted("ben-pha", "https://www.tiktok.com/@a.b/video/1"))
        self.assertEqual(phim.every()["ben-pha"]["tiktok_at"][11:16], "19:00")
        with self.assertRaises(common.StudioError):
            phim.posted("ben-pha", "https://youtube.com/shorts/abcDEF12_-x")

    def test_youtube_sends_a_film_in_pieces_and_survives_a_fault(self):
        clip, seen, box = common.STORIES / "phim.mp4", [], {"got": b"", "fault": True}
        clip.write_bytes(bytes(range(250)) * 4)

        def reply(status, body=None, **headers):
            return mock.Mock(status_code=status, headers=headers, json=lambda: body or {})

        def post(url, **call):
            if url == youtube.EXCHANGE:
                return reply(200, {"access_token": "x"})
            seen.append(call["json"])
            return reply(200, Location="place")

        def put(url, data, headers, timeout):
            if box["fault"] and box["got"]:
                box["fault"] = False
                raise youtube.requests.ConnectionError
            if data:
                self.assertTrue(headers["Content-Range"].startswith(f"bytes {len(box['got'])}-"))
            box["got"] += data
            return reply(200, {"id": "abcDEF12_-x"}) if len(box["got"]) == 1000 else reply(308, Range=f"bytes=0-{len(box['got']) - 1}")

        own = common.CONFIG["channel"]["youtube"]["id"]
        common.write_json(youtube.APP, {"installed": {"client_id": "c", "client_secret": "s"}})
        common.write_json(youtube.TOKEN, {"refresh_token": "r"})
        folder = common.STORIES / "ben-pha"
        common.write_json(folder / "phim-bai.json", {"tiktok": {"text": "a"}, "youtube": {"title": "Máy 13", "text": "0:00 Một"}})
        with mock.patch.object(cards, "inspect", return_value=(480, (cards.WIDTH, cards.HEIGHT))):
            phim.add("ben-pha", clip)
        with mock.patch.object(youtube.requests, "post", side_effect=post), mock.patch.object(youtube.requests, "put", side_effect=put), \
                mock.patch.object(youtube.requests, "get", return_value=reply(200, {"items": [{"id": "kenh-khac"}]})) as channel, \
                mock.patch.object(youtube, "PIECE", 400), mock.patch.object(youtube.time, "sleep"):
            with self.assertRaises(common.StudioError):  # the wrong channel gets nothing
                youtube.run()
            self.assertEqual(seen, [])
            channel.return_value = reply(200, {"items": [{"id": own}]})
            done = youtube.run()
            self.assertEqual(youtube.run(), [])  # and nothing twice
        self.assertEqual((box["got"], box["fault"], len(done)), (clip.read_bytes(), False, 1))
        status = seen[0]["status"]
        self.assertEqual((status["privacyStatus"], status["containsSyntheticMedia"], status["publishAt"][11:]), ("private", True, "13:30:00Z"))
        self.assertEqual(phim.every()["ben-pha"]["youtube_url"], "https://youtu.be/abcDEF12_-x")
        self.assertEqual(jobs.plan()["films"][0]["left"], ["tiktok"])

    def test_a_story_whose_viewers_wait_comes_first(self):
        common.write_json(common.STORIES / "a-moi.json", {**self.sample, "series": "a-moi"})
        self.assertEqual(jobs.names(), ["a-moi", "ben-pha"])
        common.write_json(jobs.state_path("ben-pha"), {"started": "2026", "files": {}, "posts": {"1": {"status": "da-hen"}}})
        common.write_json(jobs.state_path("a-moi"), {"started": "2025", "files": {}, "posts": {}})
        self.assertEqual(jobs.names(), ["ben-pha", "a-moi"])

    def test_next_can_put_one_story_first(self):
        other = {**json.loads(json.dumps(SAMPLE)), "series": "truyen-hai", "title": "Con đò neo giữa sân gạch", "title_highlight": "sân gạch"}
        common.write_json(common.STORIES / "truyen-hai.json", other)
        with mock.patch.object(story, "NARRATOR_ONLY", {*story.NARRATOR_ONLY, "truyen-hai"}):  # this test is about the queue, not the voices
            self.assertEqual([jobs.next_job()["story"], jobs.next_job("truyen-hai")["story"]], ["ben-pha", "truyen-hai"])

    def test_post_live_on_tiktok_still_gets_its_youtube_hour(self):
        with common.edit_json(jobs.state_path("ben-pha")) as data:
            data["posts"] = {"1": {"status": "da-dang", "scheduled": {"tiktok": "2099-01-04T21:30:00+07:00"}}, "2": {"status": "cho-duyet"}}
        self.run_at("06:00", lambda: jobs.scheduled("ben-pha", 1, "youtube", "2099-01-05T09:30:00+07:00"))
        self.assertEqual(jobs.state("ben-pha")["posts"]["1"]["status"], "da-dang")
        plan = self.run_at("06:00", jobs.plan)
        self.assertEqual((plan["youtube_left"], plan["plan"][0]["youtube"][11:16]), ([], "13:00"))  # 09:30 is taken

    def test_post_with_only_a_youtube_hour_still_waits_for_tiktok(self):
        with common.edit_json(jobs.state_path("ben-pha")) as data:
            data["posts"] = {"1": {"status": "cho-duyet"}}
        when = self.run_at("08:00", jobs.plan)["plan"][0]["youtube"]
        self.run_at("08:00", lambda: jobs.scheduled("ben-pha", 1, "youtube", when))
        item = self.run_at("08:05", jobs.plan)["plan"][0]
        self.assertEqual((item["left"], item["youtube"]), (["tiktok"], when))

    def test_movement_in_stages_is_drawn_one_from_the_other(self):
        scene = self.sample["posts"][0]["scenes"][0]
        scene["motion"] = ["her head turns a little left", "her head turns fully to the viewer"]
        self.sample["posts"][0]["khung_dong"] = 15
        self.save()
        made = story.load("ben-pha")
        everything = jobs.shots(made)
        self.assertEqual([everything[file]["attach"] for file in ("dong-01", "dong-01-2")], [["canh-01"], ["dong-01"]])
        self.assertIn("fully to the viewer", everything["dong-01-2"]["prompt"])
        self.assertTrue(jobs.given_up({"files": {"dong-01": {"failed": "x"}}}, "dong-01-2"))
        self.assertFalse(jobs.given_up({"files": {"dong-01-2": {"failed": "x"}}}, "dong-01"))
        self.sample["posts"][0]["khung_dong"] = 1
        self.assertTrue(any("khung_dong" in problem for problem in story.check(self.sample)))
        scene["motion"], scene["may_quay"] = "moves", "bay"
        self.assertEqual(sum("cảnh 1 " in problem or "cảnh 1:" in problem for problem in story.check(self.sample)), 2)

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
        ops.begin("hen-gio", ops.POSTING)  # uploading runs beside the main run, but only once
        with self.assertRaises(common.StudioError):
            ops.begin("hen-gio", ops.POSTING)
        ops.end(ops.POSTING)
        self.assertTrue(ops.LOCK.exists())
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
        cards.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=1080x1920:r=30:d=5", "-f", "lavfi", "-i", "sine=frequency=220:duration=5", "-shortest", "-pix_fmt", "yuv420p", folder / "video.mp4")  # the video carries the reading
        with self.assertRaises(common.StudioError):
            short.make("ben-pha", 1)
        with common.edit_json(jobs.state_path("ben-pha")) as data:
            data["posts"] = {"1": {"status": "cho-duyet"}}
        with mock.patch.object(voice, "wanted", return_value=True), self.assertRaises(common.StudioError):  # no reading, no Short
            short.make("ben-pha", 1)
        voice.path("ben-pha", 1).parent.mkdir(parents=True)
        cards.ffmpeg("-f", "lavfi", "-i", "sine=frequency=220:duration=5", voice.path("ben-pha", 1))
        with mock.patch.object(voice, "wanted", return_value=True):
            short.make("ben-pha", 1)
        self.assertLess((folder / "short.mp4").stat().st_size, short.LIMIT)
        loud = cards.ffmpeg("-i", folder / "short.mp4", "-af", "volumedetect", "-vn", "-f", "null", "-", capture=True)
        self.assertGreater(float(loud.split("mean_volume:")[1].split()[0]), -35)
        self.assertLessEqual(len((folder / "short.txt").read_text(encoding="utf-8").split("\n")[0]), 100)

    def test_a_scene_made_as_video_by_codex_fills_the_frame_at_the_scene_length(self):
        from studio import motion
        source, target = common.STORIES / "codex.mp4", common.STORIES / "scene.mp4"
        cards.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=540x720:r=24:d=2", "-pix_fmt", "yuv420p", source)  # shorter than the scene
        motion.clip([cards.Image.new("RGB", (360, 480))], 90, target, film=source)
        seconds, shape = cards.inspect(target)
        self.assertEqual((shape, round(seconds)), ((360, 480), 3))

    def test_finished_pictures_wait_for_the_narration(self):
        with self.assertRaises(common.StudioError):  # a flat reading by one voice is not accepted
            voice.script(self.sample, self.sample["posts"][0])
        self.sample["giong"] = {"ke": {"giong": voice.NARRATOR, "tuoi": 30}, "ma": {"giong": "Andea Vu", "tuoi": 61}}
        for scene in self.sample["posts"][0]["scenes"]:
            scene["doc"] = [["ke", f"[hạ giọng] {scene['voiceover']}"]]
        self.sample["posts"][0]["scenes"][1]["doc"][0][0] = "ma"
        self.save()
        with mock.patch.object(voice, "wanted", return_value=True):
            job = jobs.next_job()
            for _ in range(200):
                if job["do"] == "ve":
                    self.draw()
                elif job["do"] == "soat":
                    for item in job["files"]:
                        jobs.approve(job["story"], item["file"])
                else:
                    break
                job = jobs.next_job()
        self.assertEqual((job["do"], job["index"], [person["giong"] for person in job["voices"].values()]), ("giong", 1, [voice.NARRATOR, "Andea Vu"]))
        self.assertTrue(job["text"].split("\n")[1].startswith("Speaker 2: [hạ giọng] "))
        self.assertEqual(len(job["text"].split("\n")), len(SAMPLE["posts"][0]["scenes"]))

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
        def used_up(*args, **more):
            self.fake(*args, **more)
            return 95.0
        with mock.patch.object(codex, "draw", side_effect=used_up), mock.patch.dict(jobs.CODEX, weekly_stop_percent=80):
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
