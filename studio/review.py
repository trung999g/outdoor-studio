"""A review page on this computer only. Nothing here is reachable from the network."""
import json
import os
import pathlib
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import jobs, kehoach, ops, progress
from .common import CONFIG, STORIES, StudioError, log

TYPES = {".jpg": "image/jpeg", ".png": "image/png", ".mp4": "video/mp4"}
TOKEN = secrets.token_urlsafe(24)


class Page(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, body, kind="application/json; charset=utf-8", status=200, **headers):
        body = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        for key, value in {"Content-Type": kind, "Content-Length": len(body), "Cache-Control": "no-store",
                           "X-Frame-Options": "DENY", **headers}.items():
            self.send_header(key.replace("_", "-"), str(value))
        self.end_headers()
        self.wfile.write(body)

    def local(self):
        """Refuse other sites that point their own name at this computer."""
        port = self.server.server_port
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def do_GET(self):
        if not self.local():
            return self.reply({"error": "Không được phép"}, status=403)
        path = self.path.split("?")[0]
        if path == "/":
            page = pathlib.Path(__file__).with_name("review.html").read_text(encoding="utf-8")
            return self.reply(page.replace("__TOKEN__", TOKEN).encode(), "text/html; charset=utf-8")
        if path == "/api/posts":
            return self.reply({**jobs.overview(), "progress": progress.latest(), "plan": kehoach.status(), "ops": ops.summary()})
        target = (STORIES / path.removeprefix("/files/")).resolve()
        if (not path.startswith("/files/") or not target.is_relative_to(STORIES)
                or target.suffix not in TYPES or not target.is_file()):
            return self.reply({"error": "Không có tệp"}, status=404)
        data, kind = target.read_bytes(), TYPES[target.suffix]
        first, _, last = self.headers.get("Range", "").removeprefix("bytes=").partition("-")
        if first.isdigit() and int(first) < len(data):  # browsers need ranges to seek in a video
            start, end = int(first), min(int(last) if last.isdigit() else len(data) - 1, len(data) - 1)
            return self.reply(data[start:end + 1], kind, 206, Accept_Ranges="bytes",
                              Content_Range=f"bytes {start}-{end}/{len(data)}")
        return self.reply(data, kind, Accept_Ranges="bytes")

    def do_POST(self):
        if not self.local() or not secrets.compare_digest(self.headers.get("X-Studio", ""), TOKEN):
            return self.reply({"error": "Trang đã cũ, hãy tải lại"}, status=403)
        try:
            body = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 10_000)))
            name, action = body["story"], body["action"]
            if name not in jobs.names():
                raise StudioError("Không có truyện này")
            if action == "ve-lai":
                jobs.redo(name, body["file"], body["note"], by_owner=True)
            elif action == "mo-thu-muc":
                os.startfile(STORIES / name / f"bai-{int(body['index'])}")
            elif action in jobs.STEPS:
                jobs.decide(name, int(body["index"]), action, body.get("views"))
            else:
                raise StudioError("Lệnh lạ")
            return self.reply({"ok": True})
        except StudioError as error:
            return self.reply({"error": str(error)}, status=400)
        except (KeyError, TypeError, ValueError, OSError):
            return self.reply({"error": "Yêu cầu không hợp lệ"}, status=400)


def serve():
    server = ThreadingHTTPServer(("127.0.0.1", CONFIG["review_port"]), Page)
    log(f"Trang duyệt: http://127.0.0.1:{server.server_port}")
    server.serve_forever()
