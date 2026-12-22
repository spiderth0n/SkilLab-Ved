"""Wake-word configuration for Ved's desktop listener.

The default wake word is "Ved". Ved's wake-word check transcribes short audio
bursts with a tiny Whisper model and looks for the word in the text, so any word works.
openWakeWord (the engine behind the `ultron-desktop` extra) is not used for this,
because it has no preset for "Ved".

Change it with the `VED_WAKE_WORD` environment variable (for example in `.env`).
The old name `FRIDAY_WAKE_WORD` still works when `VED_WAKE_WORD` is unset.
Keep the alias table in step with `frontend/src/lib/wakeWord.ts`, the browser
HUD's copy.
"""

from __future__ import annotations

import os
import re

DEFAULT_WAKE_WORD = "Ved"

# Common speech-to-text mishearings, keyed by the lower-case wake word.
_ALIASES: dict[str, tuple[str, ...]] = {
    "ved": (
        "veds",
        "vedd",
        "veed",
        "wade",
    ),
}


def _clean(word: str) -> str:
    word = re.sub(r"[^\w '-]", " ", word, flags=re.UNICODE)
    return re.sub(r"\s+", " ", word).strip()[:40]


def wake_word() -> str:
    """The configured wake word.

    `VED_WAKE_WORD`, else the old `FRIDAY_WAKE_WORD`, else "Ved".
    """
    return (
        _clean(
            os.environ.get("VED_WAKE_WORD") or os.environ.get("FRIDAY_WAKE_WORD", "")
        )
        or DEFAULT_WAKE_WORD
    )


def wake_pattern(word: str | None = None) -> str:
    """Regex source (one capture group) for the wake word and its mishearings."""
    main = (_clean(word) if word else "") or wake_word()
    key = main.lower()
    variants = sorted({key, *_ALIASES.get(key, ())}, key=len, reverse=True)
    return "(" + "|".join(re.escape(v).replace(r"\ ", r"\s+") for v in variants) + ")"
