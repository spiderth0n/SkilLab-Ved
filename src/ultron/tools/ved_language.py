"""MCP tools: Ved asks SkilLab-Lingo which language the person uses."""

from __future__ import annotations

import json
from typing import Any

from ultron.core.types import ToolResult
from ultron.tools._stubs import BaseTool, ToolSpec


class VedLanguageTool(BaseTool):
    """Detect the language of voice or text input, or take one interview turn."""

    tool_id = "ved_language"

    @property
    def spec(self) -> ToolSpec:
        return ToolSpec(
            name="ved_language",
            description=(
                "Detect the language of the user's voice or text input with "
                "SkilLab-Lingo (optional, off unless "
                "SKILLAB_LANGUAGE_ENGINE=on). Supported languages run natively; "
                "Bengali, Hinglish and others go to Polyglot; unknown-language "
                "input goes to Lingo's unknown-language handler. "
                "mode=interview takes one RAID interview turn; forward=true "
                "sends the input on through the Router."
            ),
            parameters={
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "What the user said or typed.",
                    },
                    "mode": {
                        "type": "string",
                        "enum": ["detect", "interview"],
                        "description": "detect (default) or interview.",
                    },
                    "language": {
                        "type": "string",
                        "description": "Interview language, when chosen.",
                    },
                    "forward": {
                        "type": "boolean",
                        "description": "Send the input on through the Router.",
                    },
                    "chain": {
                        "type": "boolean",
                        "description": (
                            "With forward: Skimmer then P-Delay (default true)."
                        ),
                    },
                    "session_id": {
                        "type": "string",
                        "description": "Interview session to continue.",
                    },
                    "url": {"type": "string", "description": "RAID address."},
                },
                "required": ["text"],
            },
            category="language",
        )

    def execute(self, **params: Any) -> ToolResult:
        from ultron.speech.ved_language import handle

        try:
            out = handle(
                str(params.get("text") or ""),
                mode=str(params.get("mode") or "detect"),
                language=str(params.get("language") or ""),
                forward=bool(params.get("forward")),
                chain=params.get("chain") is not False,
                url=str(params.get("url") or ""),
                session_id=params.get("session_id") or None,
            )
            return ToolResult(
                tool_name="ved_language",
                content=json.dumps(out, ensure_ascii=False),
                success=True,
            )
        except Exception as exc:  # noqa: BLE001 - report, never crash the server
            return ToolResult(
                tool_name="ved_language",
                content=f"ved_language failed: {exc}",
                success=False,
            )
