"""Ved's side of the RAID interview: it repeats lines and passes answers."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from ultron.speech.raid_interview import RaidClient, run_interview


def script(*lines):
    calls = []

    def turn(text="", session_id=None):
        calls.append((text, session_id))
        i = len(calls) - 1
        return {"session_id": "s1", "say": lines[i], "done": i == len(lines) - 1}

    return turn, calls


def test_says_each_line_and_relays_each_answer():
    turn, calls = script("May I begin?", "What do you do first?", "Thank you.")
    said, answers = [], iter(["yes", "I open the till"])
    assert run_interview(turn, said.append, lambda: next(answers)) == "s1"
    assert said == ["May I begin?", "What do you do first?", "Thank you."]
    assert calls == [("", None), ("yes", "s1"), ("I open the till", "s1")]


def test_leaving_wraps_up():
    turn, calls = script("May I begin?", "That is fine.", "unused")
    said = []
    run_interview(turn, said.append, lambda: None)
    assert calls[-1] == ("stop", "s1") and said[-1] == "That is fine."


def test_client_talks_to_the_ved_door(monkeypatch):
    got = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            got.append((self.path, body, self.headers.get("Authorization")))
            out = json.dumps({"session_id": "s1", "say": "hi", "done": True}).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        def log_message(self, *args):
            return

    srv = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.delenv("SKILLAB_RAID_KEY", raising=False)
    try:
        url = f"http://127.0.0.1:{srv.server_port}/"
        reply = RaidClient(url).turn("hello", "s1")
        RaidClient(url, language="Hindi").turn("नमस्ते")
    finally:
        srv.shutdown()
        srv.server_close()
    assert reply["say"] == "hi"
    hindi = {"text": "नमस्ते", "session_id": None, "language": "Hindi"}
    assert got == [
        ("/v1/ved/turn", {"text": "hello", "session_id": "s1"}, None),
        ("/v1/ved/turn", hindi, None),
    ]


def test_only_http_addresses():
    with pytest.raises(ValueError):
        RaidClient("file:///etc/passwd")
