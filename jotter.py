"""
Jotter launcher: serves jotter.html on this computer only and lets it read and
write .md files in your notes folder. Python standard library only, nothing to install.

Usage:
    python jotter.py                     # notes go in a "notes" folder next to this script
    python jotter.py "C:\\path\\to\\notes"   # or use any folder you like

Keep the window open while you use Jotter; close it to stop.
"""

import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

SCRIPT_DIR = Path(__file__).resolve().parent
HTML_FILE = SCRIPT_DIR / "jotter.html"
NOTES_DIR = Path(sys.argv[1]).expanduser().resolve() if len(sys.argv) > 1 else SCRIPT_DIR / "notes"
FIRST_PORT = 8765
FORBIDDEN_CHARS = set('\\/:*?"<>|')


def safe_note_path(raw_name):
    """Turns a URL-encoded file name into a path inside NOTES_DIR, or None if it isn't a plain .md name."""
    name = unquote(raw_name)
    if (not name.lower().endswith(".md") or name.startswith(".")
            or any(char in FORBIDDEN_CHARS for char in name)):
        return None
    return NOTES_DIR / name


class JotterHandler(BaseHTTPRequestHandler):

    def send_body(self, status, body, content_type="text/plain; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def request_is_trusted(self):
        """Only answer pages served from this computer (blocks other websites poking the API)."""
        host = self.headers.get("Host", "").split(":")[0]
        if host not in ("127.0.0.1", "localhost"):
            return False
        # Changes must carry this header; other sites can't add it without a CORS preflight we never allow.
        if self.command in ("PUT", "DELETE") and self.headers.get("X-Jotter") != "1":
            return False
        return True

    def note_path_from_url(self):
        prefix = "/api/files/"
        return safe_note_path(self.path[len(prefix):]) if self.path.startswith(prefix) else None

    def do_GET(self):
        if not self.request_is_trusted():
            return self.send_body(403, b"Forbidden")
        if self.path in ("/", "/jotter.html"):
            return self.send_body(200, HTML_FILE.read_bytes(), "text/html; charset=utf-8")
        if self.path == "/api/files":
            files = sorted(entry.name for entry in NOTES_DIR.iterdir()
                           if entry.is_file() and entry.suffix.lower() == ".md" and not entry.name.startswith("."))
            body = json.dumps({"folder": str(NOTES_DIR), "files": files}).encode("utf-8")
            return self.send_body(200, body, "application/json")
        note_path = self.note_path_from_url()
        if note_path and note_path.is_file():
            return self.send_body(200, note_path.read_bytes())
        self.send_body(404, b"Not found")

    def do_PUT(self):
        note_path = self.note_path_from_url()
        if not self.request_is_trusted() or not note_path:
            return self.send_body(403, b"Forbidden")
        content = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        # Write to a temporary file first, then swap it in, so a crash can't leave half a note
        temp_path = note_path.with_name(f".{note_path.name}.tmp")
        temp_path.write_bytes(content)
        os.replace(temp_path, note_path)
        self.send_body(200, b"Saved")

    def do_DELETE(self):
        note_path = self.note_path_from_url()
        if not self.request_is_trusted() or not note_path:
            return self.send_body(403, b"Forbidden")
        note_path.unlink(missing_ok=True)
        self.send_body(200, b"Deleted")

    def log_message(self, *args):
        pass  # keep the console quiet


def start_server():
    """Uses the first free port from FIRST_PORT upwards, listening on this computer only."""
    for port in range(FIRST_PORT, FIRST_PORT + 20):
        try:
            return ThreadingHTTPServer(("127.0.0.1", port), JotterHandler), port
        except OSError:
            continue
    sys.exit("Couldn't find a free port for Jotter.")


if __name__ == "__main__":
    if not HTML_FILE.exists():
        sys.exit(f"jotter.html needs to be in the same folder as this script ({SCRIPT_DIR}).")
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    server, port = start_server()
    address = f"http://127.0.0.1:{port}/"
    print(f"Jotter is running at {address}")
    print(f"Notes folder: {NOTES_DIR}")
    print("Keep this window open while you use Jotter. Close it (or press Ctrl+C) to stop.")
    # Open the browser on a separate thread so it can never hold up the server
    threading.Timer(0.5, webbrowser.open, args=[address]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
