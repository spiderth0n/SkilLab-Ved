"""ved language: which language the user speaks, as SkilLab-Lingo sees it."""

from __future__ import annotations

import json

import click


@click.command("language")
@click.argument("text")
@click.option(
    "--interview", is_flag=True, help="Take one RAID interview turn with this text."
)
@click.option(
    "--forward",
    is_flag=True,
    help="Send the input on through the Router (Lingo, Skimmer, P-Delay).",
)
@click.option("--session-id", default="", help="Interview session to continue.")
@click.option("--url", default="", help="RAID address.")
@click.option("--language", default="", help="Interview language, when chosen.")
def language(
    text: str, interview: bool, forward: bool, session_id: str, url: str, language: str
) -> None:
    """Detect the language of TEXT.

    Off unless SKILLAB_LANGUAGE_ENGINE=on and SkilLab-Lingo is installed.
    """
    from ultron.speech.ved_language import handle

    out = handle(
        text,
        mode="interview" if interview else "detect",
        language=language,
        forward=forward,
        url=url,
        session_id=session_id or None,
    )
    click.echo(json.dumps(out, ensure_ascii=False, indent=2))
