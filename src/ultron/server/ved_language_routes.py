"""HTTP door: POST /v1/ved/language."""

from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class LanguageIn(BaseModel):
    text: str = ""
    mode: str = "detect"
    language: str = ""
    forward: bool = False
    chain: bool = True
    session_id: Optional[str] = None
    url: str = ""


@router.post("/v1/ved/language")
def ved_language(body: LanguageIn) -> Dict[str, Any]:
    from ultron.speech.ved_language import handle

    return handle(
        body.text,
        mode=body.mode,
        language=body.language,
        forward=body.forward,
        chain=body.chain,
        url=body.url,
        session_id=body.session_id,
    )
