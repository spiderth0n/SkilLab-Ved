"""Ved's optional hook for the Language Engine (SkilLab-Lingo).

Ved interviews and voice or text input ask Lingo which language the person uses. A
supported language (English, Hindi, Spanish,
Tamil, Arabic) runs natively with Lingo's interview lines, as RAID does.
A language Lingo recognizes but does not
support yet (Bengali, Hinglish), or one it does not know, goes to Polyglot, and the note
says so.
Text whose language detection cannot name goes to Lingo's unknown-language handler:
flagged, sampled and queued for review.

Lingo is optional. Without it, or with SKILLAB_LANGUAGE_ENGINE off, every function says
the engine is off and Ved behaves
as before.
"""

from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path
from typing import Any, Dict, Optional

OFF = {"on": False, "action": "off"}


def _load(name: str) -> Any | None:
    try:
        return importlib.import_module(name)
    except ImportError:
        pass
    near = Path(__file__).resolve().parents[3]
    roots = (
        [Path(os.environ["SKILLAB_LINGO_PATH"]).expanduser()]
        if os.environ.get("SKILLAB_LINGO_PATH")
        else []
    )
    for p in (
        roots
        + [near / n for n in ("lingo", "Lingo", "SkilLab-Lingo")]
        + [near.parent / n for n in ("lingo", "Lingo", "SkilLab-Lingo")]
    ):
        if (p / "src/skillab_lingo/__init__.py").is_file():
            if str(p / "src") not in sys.path:
                sys.path.append(str(p / "src"))
            importlib.invalidate_caches()
            try:
                return importlib.import_module(name)
            except ImportError:
                return None
    return None


def engine() -> Any | None:
    """SkilLab-Lingo when it is installed or checked out nearby, else None."""
    return _load("skillab_lingo")


def enabled(on: Optional[bool] = None) -> bool:
    """On when asked, or when SKILLAB_LANGUAGE_ENGINE=on (or Lingo's config
    says so), and Lingo is there."""
    lingo = engine()
    if lingo is None or on is False:
        return False
    if on is True:
        return True
    try:
        return bool(lingo.load_config()["enabled"])
    except Exception:  # noqa: BLE001 - an unreadable config means off
        return os.environ.get("SKILLAB_LANGUAGE_ENGINE", "").lower() in (
            "on",
            "1",
            "true",
            "yes",
        )


def _short_reply(text: str, unknown: Dict[str, Any]) -> bool:
    """A short Latin-letter reply ('yes', 'ok', '2') is an answer in the
    conversation, not an unknown language."""
    return (
        unknown.get("flag") == "unknown-language"
        and text.isascii()
        and len(text.split()) <= 2
        and len(text) <= 20
    )


def inspect(text: str, on: Optional[bool] = None) -> Dict[str, Any]:
    """What Ved does with this input: native, polyglot, unknown or off."""
    if not enabled(on):
        return dict(OFF)
    lingo = engine()
    text = (text or "").strip()
    unknown = lingo.unknown_check(text) if text else {"unknown": False}
    if unknown.get("unknown") and not _short_reply(text, unknown):
        return {
            "on": True,
            "action": "unknown",
            "language": None,
            "unknown": unknown,
            "note": (
                "This looks like an injection attempt, so it went to MalSkill."
                if unknown.get("flag") == "suspected-injection"
                else (
                    "I could not tell which language this is. It is flagged "
                    "and queued for review; I did not guess."
                )
            ),
        }
    found = lingo.detect(text)
    code = found["code"]
    base = {"on": True, "language": {"code": code, "name": found["name"]}}
    if code in ("en", None):
        return {**base, "action": "native", "note": ""}
    prep = lingo.understand(text)
    if code in getattr(lingo, "UNSUPPORTED", ()) or not prep.get("ok"):
        note = prep.get("note") or (
            f"{found['name']} is not supported by the Language Engine. "
            "Polyglot handles it."
        )
        return {**base, "action": "polyglot", "fallback": "polyglot", "note": note}
    return {**base, "action": "native", "note": prep.get("confirmation", "")}


def interview_language(
    text: str, chosen: str = "", on: Optional[bool] = None
) -> Dict[str, Any]:
    """The language to start or hold the RAID interview in, from what the person said.

    A chosen language wins. Supported: that language. Unsupported: English lines, with
    the Polyglot note.
    Unknown: no language, and the handler's result.
    """
    seen = inspect(text, on)
    if chosen:
        return {**seen, "interview_language": chosen}
    if seen["action"] == "native":
        code = seen["language"]["code"]
        return {**seen, "interview_language": "" if code == "en" else code}
    return {**seen, "interview_language": ""}


def forward(
    text: str,
    router: Any = None,
    on: Optional[bool] = None,
    chain: bool = True,
    **kw: Any,
) -> Dict[str, Any]:
    """Send voice or text input on: Ved, then Lingo, then the Router,
    then Skimmer and P-Delay when chained.

    Unknown-language input stops here and comes back with the handler's result.
    """
    seen = inspect(text, on)
    if seen["action"] == "unknown":
        return {"language": seen, "routed": None}
    if router is None:
        from skillab_router import (  # optional, only when forwarding
            Router,
            RouterConfig,
        )

        router = Router(RouterConfig())
    if seen["action"] == "off":
        res = router.route(text, **kw)
    else:
        res = router.route(text, language_engine=True, chain=chain, **kw)
    out = res.to_dict() if hasattr(res, "to_dict") else res
    return {"language": seen, "routed": out}


__all__ = ["enabled", "engine", "forward", "inspect", "interview_language"]
