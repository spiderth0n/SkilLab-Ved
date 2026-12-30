"""Ved's side of the SkilLab-RAID interview.

Say the line, pass the answer back, stop when RAID says so.

Ved is only the voice here. RAID sends one line at a time; Ved never sees the
checklist, the topics or how sure RAID is.
"""

from __future__ import annotations

import json
import os
import urllib.request
from typing import Any, Callable, Dict, Optional

from ultron.speech import lingo

DEFAULT_URL = "http://127.0.0.1:8791"


class RaidClient:
    """Talks to RAID's POST /v1/ved/turn."""

    def __init__(
        self, url: str = "", timeout: float = 30.0, language: str = ""
    ) -> None:
        self.url = (url or os.environ.get("VED_RAID_URL") or DEFAULT_URL).rstrip("/")
        if not self.url.startswith(("http://", "https://")):
            raise ValueError("the RAID address must start with http:// or https://")
        self.timeout = timeout
        self.language = language
        self.language_note = ""

    def turn(self, text: str = "", session_id: Optional[str] = None) -> Dict[str, Any]:
        headers = {"Content-Type": "application/json"}
        key = os.environ.get("SKILLAB_RAID_KEY")
        if key:
            headers["Authorization"] = f"Bearer {key}"
        data = {"text": text, "session_id": session_id}
        language = self.language
        self.language_note = ""
        if not session_id and not language and lingo.enabled():
            # RAID then moves to a supported language at the first answer that shows it
            language = "auto"
        elif session_id and text and lingo.enabled():
            seen = lingo.inspect(text)
            if seen["action"] in ("polyglot", "unknown"):
                self.language_note = seen["note"]
        if language:
            data["language"] = language
        body = json.dumps(data).encode("utf-8")
        req = urllib.request.Request(
            self.url + "/v1/ved/turn", data=body, headers=headers, method="POST"
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as r:  # noqa: S310
            reply = json.loads(r.read().decode("utf-8"))
        if self.language_note and reply.get("say"):
            reply = {
                **reply,
                "say": self.language_note + chr(10) + reply["say"],
                "language_note": self.language_note,
            }
        return reply


def run_interview(
    turn: Callable[..., Dict[str, Any]],
    say: Callable[[str], None],
    listen: Callable[[], Optional[str]],
) -> str:
    """Run one interview and return its session id.

    listen returns the person's words, "" when nothing was heard, or None when
    they left. Leaving is passed on as "stop" so RAID can wrap up.
    """
    reply = turn()
    say(reply["say"])
    while not reply["done"]:
        heard = listen()
        reply = turn("stop" if heard is None else heard, reply["session_id"])
        say(reply["say"])
        if heard is None:
            break
    return reply["session_id"]


__all__ = ["DEFAULT_URL", "RaidClient", "run_interview"]
