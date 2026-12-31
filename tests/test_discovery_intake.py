"""Unit tests for Ved conversational discovery intake."""

from __future__ import annotations

import pytest

from ultron.discovery_intake import DiscoveryIntakeSession


def test_ved_discovery_intake_flow():
    sess = DiscoveryIntakeSession(user_id="client-01")
    first = sess.next_prompt()
    assert first["stage"] == "consent"

    with pytest.raises(ValueError):
        sess.submit_answer("why_ai", "Should fail before consent")

    q1 = sess.grant_consent(privacy_notice_ack=True)
    assert q1["stage"] == "intake"
    assert q1["question_id"] == "why_ai"

    sess.submit_answer("why_ai", "Reliable daily engineering workflows")
    sess.submit_answer("how_ai", "Single prompts in chat today")
    sess.submit_answer("target_goal", "End-to-end Python security and docs pipeline")
    sess.submit_answer("languages", "English, Gujarati, Marathi")
    done = sess.submit_answer("study_period", "14 days please")

    assert done["completed"] is True
    assert done["stage"] == "ready"
    payload = sess.to_router_payload()
    assert payload["period_days"] == 14
    assert payload["consent_granted"] is True
    assert len(payload["intake_answers"]) == 5
