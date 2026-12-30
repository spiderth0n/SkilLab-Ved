"""One call behind Ved's language doors (CLI, MCP, HTTP)."""

from __future__ import annotations

from typing import Any, Dict, Optional

from ultron.speech import lingo


def handle(
    text: str,
    mode: str = "detect",
    language: str = "",
    forward: bool = False,
    chain: bool = True,
    url: str = "",
    session_id: Optional[str] = None,
    on: Optional[bool] = None,
) -> Dict[str, Any]:
    """mode "detect": what Ved would do with this voice or text input.
    mode "interview": one RAID interview turn, with the language decided by Lingo.
    forward: also send the input on through the Router (Lingo, Skimmer, P-Delay).
    """
    if mode == "interview":
        from ultron.speech.raid_interview import RaidClient

        client = RaidClient(url, language=language)
        reply = client.turn(text, session_id)
        seen = (
            lingo.inspect(text, on)
            if text
            else {
                "on": lingo.enabled(on),
                "action": "off" if not lingo.enabled(on) else "none",
            }
        )
        return {"interview": reply, "language": seen}
    seen = lingo.inspect(text, on)
    out: Dict[str, Any] = {"language": seen}
    if forward:
        out = lingo.forward(text, on=on, chain=chain)
    return out
