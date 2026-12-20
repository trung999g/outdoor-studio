"""Upload to YouTube through Google's own API and let YouTube publish at the planned hour.

The browser tools stop at 10 MB; this sends a film of any size. The owner makes the Google app and gives consent once
(`youtube-login`, docs/YOUTUBE-API.md). Both secrets stay in `stories/nhat-ky/`, which Git ignores, and are never printed.
"""
import base64
import datetime as dt
import hashlib
import http.server
import secrets
import time
import urllib.parse
import webbrowser
from pathlib import Path

import requests

from . import jobs, ops, phim, short
from .common import CONFIG, STORIES, StudioError, log, now, parse_time, read_json, write_json

APP, TOKEN = STORIES / "nhat-ky" / "youtube-ung-dung.json", STORIES / "nhat-ky" / "youtube-khoa.json"
SCOPES = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly"
LOGIN, EXCHANGE = "https://accounts.google.com/o/oauth2/v2/auth", "https://oauth2.googleapis.com/token"
API, UPLOAD = "https://www.googleapis.com/youtube/v3", "https://www.googleapis.com/upload/youtube/v3/videos"
PIECE = 32 * 1024 * 1024  # bytes per request; Google asks for a multiple of 256 KB
TRIES = 8


def app():
    found = read_json(APP, {})
    found = found.get("installed") or {}
    if not found.get("client_id"):
        raise StudioError(f"Chưa có tệp ứng dụng Google loại Desktop app ở {APP.relative_to(STORIES.parent)}; xem docs/YOUTUBE-API.md")
    return found


def ask(fields):
    reply = requests.post(EXCHANGE, data={"client_id": app()["client_id"], "client_secret": app().get("client_secret", ""), **fields}, timeout=30)
    if reply.status_code != 200:
        why = reply.json().get("error", "") if "json" in reply.headers.get("content-type", "") else ""
        raise StudioError("Google từ chối đăng nhập" + (f" ({why})" if why else "") + "; chạy lại: python -m studio youtube-login")
    return reply.json()


def login():
    """The owner signs in and agrees in their own browser; the answer comes back to this computer only."""
    client, state, check, answer = app(), secrets.token_urlsafe(24), secrets.token_urlsafe(64), {}

    class Back(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            answer.update({key: value[0] for key, value in urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).items()})
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("Xong. Đóng trang này và quay lại cửa sổ lệnh.".encode())

        def log_message(self, *_):
            pass  # the address holds the one-time code

    with http.server.HTTPServer(("127.0.0.1", 0), Back) as server:
        server.timeout, back, until = 5, f"http://127.0.0.1:{server.server_port}", time.time() + 600
        challenge = base64.urlsafe_b64encode(hashlib.sha256(check.encode()).digest()).rstrip(b"=").decode()
        webbrowser.open(f"{LOGIN}?" + urllib.parse.urlencode({
            "client_id": client["client_id"], "redirect_uri": back, "response_type": "code", "scope": SCOPES, "state": state,
            "access_type": "offline", "prompt": "consent select_account", "code_challenge": challenge, "code_challenge_method": "S256"}))
        log("Đã mở trình duyệt. Chọn đúng kênh Thuyền âm phủ rồi bấm đồng ý (chờ tối đa 10 phút).")
        while not {"code", "error"} & set(answer) and time.time() < until:
            server.handle_request()
    if not secrets.compare_digest(answer.get("state", ""), state) or "code" not in answer:
        raise StudioError("Chưa đồng ý hoặc đã hết giờ; chưa lưu gì")
    got = ask({"grant_type": "authorization_code", "code": answer["code"], "redirect_uri": back, "code_verifier": check})
    if not got.get("refresh_token"):
        raise StudioError("Google không trả khóa dài hạn; chạy lại lệnh đăng nhập")
    right_channel(got["access_token"])
    write_json(TOKEN, {"refresh_token": got["refresh_token"]})
    log("Đã nối đúng kênh. Từ giờ máy tự tải và hẹn giờ lên YouTube.")


def right_channel(access):
    """Refuse every channel but the studio's own, before anything is uploaded."""
    reply = requests.get(f"{API}/channels", params={"part": "id", "mine": "true"}, headers={"Authorization": f"Bearer {access}"}, timeout=30)
    if reply.status_code != 200:
        raise StudioError(f"Không đọc được kênh YouTube ({reason(reply)})")
    if [item["id"] for item in reply.json().get("items", [])] != [CONFIG["channel"]["youtube"]["id"]]:
        raise StudioError("Tài khoản vừa chọn không phải kênh Thuyền âm phủ; không tải gì. Đăng nhập lại và chọn đúng kênh")


def access_token():
    saved = read_json(TOKEN, {})
    if not saved.get("refresh_token"):
        raise StudioError("YouTube chưa được nối; chạy: python -m studio youtube-login")
    return ask({"grant_type": "refresh_token", "refresh_token": saved["refresh_token"]})["access_token"]


def reason(reply):
    try:
        return reply.json()["error"]["errors"][0]["reason"]
    except (ValueError, KeyError, IndexError, TypeError):
        return f"mã {reply.status_code}"


def send(path, title, text, when):
    """Upload one file as a private video that YouTube itself makes public at `when`. Returns the video id."""
    path, head = Path(path), {"Authorization": f"Bearer {access_token()}"}
    right_channel(head["Authorization"].split()[1])
    size = path.stat().st_size
    body = {"snippet": {"title": title, "description": text, "categoryId": "24", "defaultLanguage": "vi", "defaultAudioLanguage": "vi"},
            "status": {"privacyStatus": "private", "publishAt": parse_time(when).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                       "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
    start = requests.post(UPLOAD, params={"uploadType": "resumable", "part": "snippet,status"}, json=body, timeout=60,
                          headers={**head, "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    if start.status_code != 200 or not start.headers.get("Location"):
        raise StudioError(f"YouTube không nhận video ({reason(start)})")
    place, sent, failed = start.headers["Location"], 0, 0
    with path.open("rb") as handle:
        while True:
            # After a fault, an empty request asks how much has arrived.
            handle.seek(sent)
            piece = b"" if failed else handle.read(PIECE)
            span = f"bytes {sent}-{sent + len(piece) - 1}/{size}" if piece else f"bytes */{size}"
            try:
                reply = requests.put(place, data=piece, headers={**head, "Content-Range": span}, timeout=600)
            except requests.RequestException:
                reply = None
            if reply is not None and reply.status_code in (200, 201):
                return reply.json()["id"]
            if reply is not None and reply.status_code == 308:
                sent = int(reply.headers["Range"].rsplit("-", 1)[1]) + 1 if reply.headers.get("Range") else 0
                failed = 0
                continue
            if reply is not None and reply.status_code == 401:
                head = {"Authorization": f"Bearer {access_token()}"}
            elif reply is not None and reply.status_code < 500:
                raise StudioError(f"YouTube dừng tải ({reason(reply)})")
            failed += 1
            if failed > TRIES:
                raise StudioError("Mạng lỗi quá nhiều lần khi tải YouTube; chưa có gì được đăng")
            time.sleep(min(2 ** failed, 60))


def run():
    """Upload everything that has a YouTube hour but is not on YouTube yet. Each one is written down at once."""
    ops.begin("youtube", ops.POSTING)
    done = []
    try:
        for item in waiting():
            name, when = item["story"], item["youtube"]
            if item.get("film"):
                text = read_json(STORIES / name / phim.TEXT)["youtube"]
                video = send(item["file"], text["title"], text["text"], when)
                phim.scheduled(name, "youtube", when)
                phim.posted(name, f"https://youtu.be/{video}")
            else:
                short.make(name, item["index"])
                folder = STORIES / name / f"bai-{item['index']}"
                title, _, text = (folder / "short.txt").read_text(encoding="utf-8").partition("\n")
                video = send(folder / "short.mp4", title.strip(), text.strip(), when)
                jobs.scheduled(name, item["index"], "youtube", when)
                jobs.posted(name, item["index"], f"https://youtube.com/shorts/{video}")
            done.append({"story": name, "index": item.get("index"), "youtube": when, "id": video})
            log(f"{name}: YouTube sẽ đăng lúc {parse_time(when):%H:%M %d/%m}")
    finally:
        ops.end(ops.POSTING)
    return done


def waiting():
    """What to send now, the earliest hour first."""
    plan = jobs.plan()
    items = [item for item in (*plan["films"], *plan["plan"], *plan["youtube_left"]) if "youtube" in item.get("left", ["youtube"])]
    return sorted((item for item in items if parse_time(item["youtube"]) > now()), key=lambda item: parse_time(item["youtube"]))
