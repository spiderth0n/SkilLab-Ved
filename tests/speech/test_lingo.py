"""Ved and SkilLab-Lingo: the language of interviews and of voice or text input."""

from __future__ import annotations

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from ultron.speech import lingo
from ultron.speech.raid_interview import RaidClient, run_interview

HI = "कृपया मेरे ग्राहक के लिए इनवॉइस बनाओ। धन्यवाद!"
BN = "নমস্কার, এই বৈঠকের সারাংশ লেখো। ধন্যবাদ!"
HINGLISH = "Hi, is meeting ka saransh likho please. Thanks!"
UNKNOWN = "ᏣᎳᎩ ᎦᏬᏂᎯᏍᏗ ᎦᏬᏂᎯᏍᏗ"

if lingo.engine() is None:  # installed, or checked out next to Ved
    pytest.skip("SkilLab-Lingo not available", allow_module_level=True)


@pytest.fixture(autouse=True)
def _isolated(monkeypatch, tmp_path):
    monkeypatch.setenv("SKILLAB_LINGO_REVIEW_QUEUE", str(tmp_path / "queue.jsonl"))
    for k in ("SKILLAB_LANGUAGE_ENGINE", "SKILLAB_POLYGLOT"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("SKILLAB_LANGUAGE_ENGINE_CONFIG", str(tmp_path / "le.json"))


def test_off_unless_switched_on():
    assert lingo.inspect(HI)["action"] == "off"
    assert not lingo.enabled()


def test_off_when_lingo_is_missing(monkeypatch):
    monkeypatch.setenv("SKILLAB_LANGUAGE_ENGINE", "on")
    monkeypatch.setattr(lingo, "engine", lambda: None)
    assert lingo.inspect(HI)["action"] == "off"
    assert RaidClient("http://127.0.0.1:1").language == ""


def test_supported_languages_run_natively(monkeypatch):
    monkeypatch.setenv("SKILLAB_LANGUAGE_ENGINE", "on")
    for text, code in (
        (HI, "hi"),
        ("Hola, resume esta reunión. ¡Gracias!", "es"),
        ("வணக்கம், இந்தக் கூட்டத்தின் சுருக்கம் எழுது. நன்றி!", "ta"),
        ("مرحبا، اكتب ملخص هذا الاجتماع. شكرا!", "ar"),
    ):
        seen = lingo.inspect(text)
        assert seen["action"] == "native" and seen["language"]["code"] == code
        assert lingo.interview_language(text)["interview_language"] == code


@pytest.mark.parametrize(
    "text, code", [(BN, "bn"), (HINGLISH, "hi-Latn"), ("请给我的客户写一封邮件", "zh")]
)
def test_unsupported_languages_go_to_polyglot_with_a_note(monkeypatch, text, code):
    monkeypatch.setenv("SKILLAB_LANGUAGE_ENGINE", "on")
    seen = lingo.inspect(text)
    assert (
        seen["action"] == "polyglot"
        and seen["language"]["code"] == code
        and "Polyglot" in seen["note"]
    )
    assert lingo.interview_language(text)["interview_language"] == ""


def test_unknown_language_goes_to_the_handler(monkeypatch, tmp_path):
    monkeypatch.setenv("SKILLAB_LANGUAGE_ENGINE", "on")
    seen = lingo.inspect(UNKNOWN)
    assert (
        seen["action"] == "unknown"
        and seen["unknown"]["queued"]
        and seen["unknown"]["sample"]
    )
    assert UNKNOWN[:5] in (tmp_path / "queue.jsonl").read_text(encoding="utf-8")
    assert (
        lingo.inspect("yes")["action"] == "native"
    )  # a short reply is not an unknown language


class FakeRaid(BaseHTTPRequestHandler):
    calls: list = []

    def do_POST(self):  # noqa: N802
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        FakeRaid.calls.append(body)
        n = len(FakeRaid.calls)
        out = {"session_id": "s1", "say": "line %d" % n, "done": n >= 3}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


@pytest.fixture
def raid():
    FakeRaid.calls = []
    srv = HTTPServer(("127.0.0.1", 0), FakeRaid)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield "http://127.0.0.1:%d" % srv.server_address[1]
    srv.shutdown()


def _run(url, answers):
    said = []
    it = iter(answers)
    run_interview(RaidClient(url).turn, said.append, lambda: next(it, None))
    return said


def test_interview_starts_in_auto_when_on(monkeypatch, raid):
    monkeypatch.setenv("SKILLAB_LANGUAGE_ENGINE", "on")
    _run(raid, [HI, "stop"])
    assert FakeRaid.calls[0]["language"] == "auto"


def test_interview_unchanged_when_off(raid):
    _run(raid, [BN, "stop"])
    assert "language" not in FakeRaid.calls[0]
    assert all("Polyglot" not in c.get("text", "") for c in FakeRaid.calls)


def test_interview_notes_unsupported_and_unknown(monkeypatch, raid):
    monkeypatch.setenv("SKILLAB_LANGUAGE_ENGINE", "on")
    said = _run(raid, [BN, UNKNOWN])
    assert any(s.startswith("Bengali is recognized but not supported") for s in said)
    assert any("queued for review" in s for s in said)


def test_cli_mcp_http(monkeypatch):
    from click.testing import CliRunner as ClickRunner
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from ultron.cli.language_cmd import language
    from ultron.mcp.server import MCPServer
    from ultron.server.ved_language_routes import router

    monkeypatch.setenv("SKILLAB_LANGUAGE_ENGINE", "on")
    got = ClickRunner().invoke(language, [BN])
    assert (
        got.exit_code == 0
        and json.loads(got.stdout)["language"]["action"] == "polyglot"
    )
    app = FastAPI()
    app.include_router(router)
    out = TestClient(app).post("/v1/ved/language", json={"text": HI}).json()
    assert out["language"]["action"] == "native"
    server = MCPServer.__new__(MCPServer)
    names = [t.spec.name for t in MCPServer._auto_discover_tools()]
    assert "ved_language" in names
    del server


def _router_available():
    try:
        import skillab_router  # noqa: F401

        return True
    except ImportError:
        near = Path(__file__).resolve().parents[3] / "Router" / "src"
        if near.is_dir():
            sys.path.append(str(near))
        try:
            import skillab_router  # noqa: F401

            return True
        except ImportError:
            return False


@pytest.mark.skipif(not _router_available(), reason="SkilLab-Router not installed")
def test_end_to_end_hindi_ved_lingo_router_skimmer_pdelay(monkeypatch):
    """A Hindi speaker: Ved, then Lingo, then the Router, then Skimmer,
    then P-Delay, with a fake model."""
    from skillab_router import Router, RouterConfig
    from skillab_router.providers import FakeProvider
    from skillab_router.providers.base import Completion

    class HindiModel(FakeProvider):
        offline = False

        def __init__(self):
            super().__init__()
            self.seen = []

        def complete(self, messages, max_tokens=1200, json_mode=False):
            system, user = messages[0]["content"], messages[-1]["content"]
            if system.startswith("TASK: translate"):
                text = user.split("<text>" + chr(10), 1)[1].removesuffix(
                    chr(10) + "</text>"
                )
                return Completion(
                    chr(10).join(
                        "यह विकल्प चुनें" if ln[:1].isdigit() else "यह संदेश है"
                        for ln in text.split(chr(10))
                    )
                )
            self.seen.append((system, user))
            fields = json.loads(super().complete(messages, max_tokens, json_mode).text)
            return Completion(
                json.dumps(
                    {
                        **fields,
                        "summary": "आपका काम तैयार है।",
                        "response": "यह रहा आपके ग्राहक का इनवॉइस।",
                        "assumptions": [],
                        "next_options": ["इसे छोटा करें"],
                    },
                    ensure_ascii=False,
                )
            )

    monkeypatch.setenv("SKILLAB_LANGUAGE_ENGINE", "on")
    model = HindiModel()
    router = Router(RouterConfig(), provider=model)
    waits = []
    router.sleeper = waits.append
    out = lingo.forward(HI, router=router, clarify=False)
    assert (
        out["language"]["action"] == "native"
        and out["language"]["language"]["code"] == "hi"
    )
    routed = out["routed"]
    assert routed["language_engine"]["language"]["code"] == "hi"
    assert (
        routed["language_engine"]["order"] == ["language_engine", "skimmer", "p_delay"]
        and waits
    )
    assert routed["skill"]["id"] == "invoice-drafting"
    system, user = model.seen[0]
    assert "The user writes in Hindi" in system and "मेरे ग्राहक के लिए इनवॉइस बनाओ" in user
