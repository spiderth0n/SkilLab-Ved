"""Conversational Discovery Intake for Ved (SkilLab V2 Discovery Package).

Guides a prospective client through explicit opt-in consent, privacy notice acknowledgement,
and the 5 intake questions ("how and why do you use AI", target goal, languages, 7/14-day period).
Produces a clean JSON-ready payload compatible with SkilLab-Router's discovery_study API.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

PRIVACY_SUMMARY = (
    "Before we start your 7- or 14-day discovery study: we only store minimal AI usage metadata "
    "and PII-scrubbed summaries locally on your machine. You can pause, stop, or permanently delete "
    "your study data at any time. Do you opt in and acknowledge this privacy notice?"
)

INTAKE_STEPS: tuple[dict[str, str], ...] = (
    {"id": "why_ai", "prompt": "Why do you use AI today, and what outcome do you want it to deliver reliably?"},
    {"id": "how_ai", "prompt": "How do you currently use AI in your day-to-day work?"},
    {"id": "target_goal", "prompt": "What complete workflow or goal should your SkilLab delivery machine handle?"},
    {"id": "languages", "prompt": "Which languages do you and your team work in?"},
    {"id": "study_period", "prompt": "Would you like a 7-day or 14-day study period?"},
)


@dataclass
class DiscoveryIntakeSession:
    user_id: str
    consent_granted: bool = False
    privacy_notice_ack: bool = False
    period_days: int = 7
    answers: dict[str, str] = field(default_factory=dict)

    def next_prompt(self) -> dict[str, Any]:
        if not (self.consent_granted and self.privacy_notice_ack):
            return {
                "stage": "consent",
                "prompt": PRIVACY_SUMMARY,
                "completed": False,
                "next_options": ["Grant opt-in consent and acknowledge privacy notice", "Decline and exit"],
            }
        for step in INTAKE_STEPS:
            if step["id"] not in self.answers:
                return {
                    "stage": "intake",
                    "question_id": step["id"],
                    "prompt": step["prompt"],
                    "completed": False,
                    "next_options": [f"Answer '{step['id']}'", "Pause or cancel intake"],
                }
        return {
            "stage": "ready",
            "prompt": "Discovery intake complete. Ready to start your local study period and track usage.",
            "completed": True,
            "next_options": ["Start study via SkilLab-Router discovery_study", "Review or edit answers"],
        }

    def grant_consent(self, *, privacy_notice_ack: bool = True) -> dict[str, Any]:
        self.consent_granted = True
        self.privacy_notice_ack = bool(privacy_notice_ack)
        return self.next_prompt()

    def submit_answer(self, question_id: str, answer: str) -> dict[str, Any]:
        if not (self.consent_granted and self.privacy_notice_ack):
            raise ValueError("Explicit consent and privacy notice acknowledgement are required first.")
        valid = {s["id"] for s in INTAKE_STEPS}
        if question_id not in valid:
            raise ValueError(f"Unknown question_id {question_id!r}.")
        cleaned = (answer or "").strip()
        if not cleaned:
            raise ValueError("Answer must be non-empty.")
        self.answers[question_id] = cleaned
        if question_id == "study_period" and "14" in cleaned:
            self.period_days = 14
        elif question_id == "study_period" and "7" in cleaned:
            self.period_days = 7
        return self.next_prompt()

    def to_router_payload(self) -> dict[str, Any]:
        return {
            "user_id": self.user_id,
            "period_days": self.period_days,
            "consent_granted": self.consent_granted,
            "privacy_notice_ack": self.privacy_notice_ack,
            "intake_answers": dict(self.answers),
        }
