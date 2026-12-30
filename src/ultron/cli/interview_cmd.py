"""ved interview: Ved asks how you work and SkilLab-RAID chooses the questions."""

from __future__ import annotations

import urllib.error
from typing import Optional

import click
from rich.console import Console


@click.command("interview")
@click.option("--voice", is_flag=True, help="Speak and listen instead of typing.")
@click.option("--url", default="", help="RAID address (default http://127.0.0.1:8791).")
@click.option(
    "--language", default="", help="Hold it in this language, for example Hindi."
)
def interview(voice: bool, url: str, language: str) -> None:
    """Answer about twenty questions so an assistant can work your way."""
    from ultron.speech.raid_interview import RaidClient, run_interview

    console = Console()
    session = None
    if voice:
        from ultron.cli import _voice_chat

        session = _voice_chat.VoiceSession()

    def say(text: str) -> None:
        console.print(f"Ved: {text}", markup=False)
        if session is not None:
            _voice_chat.speak(text, console, session)

    def listen() -> Optional[str]:
        if session is None:
            try:
                return input("You> ")
            except (EOFError, KeyboardInterrupt):
                return None
        heard = _voice_chat.record_voice(console, session)
        return None if heard is _voice_chat.VOICE_EXIT else (heard or "")

    try:
        run_interview(RaidClient(url, language=language).turn, say, listen)
    except (urllib.error.URLError, ValueError) as exc:
        raise click.ClickException(
            f"RAID did not answer ({exc}). Start it with: skillab-raid serve"
        ) from exc
    console.print(
        "Next options:\n  1. Review the profile: skillab-router style-twin show"
        "\n  2. Do the interview again: ved interview"
        "\n  3. Delete it: python -m styletwin revoke raid-interview",
        markup=False,
    )
