import re

import pytest

from ultron import wake


def test_default_word_is_ved(monkeypatch):
    monkeypatch.delenv("VED_WAKE_WORD", raising=False)
    monkeypatch.delenv("FRIDAY_WAKE_WORD", raising=False)
    assert wake.wake_word() == "Ved"


def test_env_overrides_word(monkeypatch):
    monkeypatch.setenv("VED_WAKE_WORD", "  Computer!! ")
    assert wake.wake_word() == "Computer"


def test_blank_env_falls_back(monkeypatch):
    monkeypatch.setenv("VED_WAKE_WORD", "   ")
    assert wake.wake_word() == "Ved"


@pytest.mark.parametrize(
    "heard",
    ["Hey Ved what's up", "veds", "okay vedd", "VEED", "wade"],
)
def test_default_pattern_matches_mishearings(heard, monkeypatch):
    monkeypatch.delenv("VED_WAKE_WORD", raising=False)
    monkeypatch.delenv("FRIDAY_WAKE_WORD", raising=False)
    assert re.search(r"\b" + wake.wake_pattern() + r"\b", heard, re.I)


def test_default_pattern_ignores_lookalikes(monkeypatch):
    monkeypatch.delenv("VED_WAKE_WORD", raising=False)
    monkeypatch.delenv("FRIDAY_WAKE_WORD", raising=False)
    assert not re.search(r"\b" + wake.wake_pattern() + r"\b", "open the fridge", re.I)


def test_custom_word_is_escaped_and_matches_spaces():
    pattern = r"\b" + wake.wake_pattern("hey buddy") + r"\b"
    assert re.search(pattern, "Hey   buddy, lights on", re.I)
    assert not re.search(r"\b" + wake.wake_pattern("a.b") + r"\b", "axb", re.I)


def test_desktop_prefix_strips_wake_word(monkeypatch):
    monkeypatch.delenv("VED_WAKE_WORD", raising=False)
    monkeypatch.delenv("FRIDAY_WAKE_WORD", raising=False)
    desktop = pytest.importorskip("ultron.ultron_desktop")
    assert (
        desktop._WAKE_PREFIX.sub("", "Hey Ved, what's the time?").strip()
        == "what's the time?"
    )


def test_default_pattern_ignores_the_old_friday_word(monkeypatch):
    monkeypatch.delenv("VED_WAKE_WORD", raising=False)
    monkeypatch.delenv("FRIDAY_WAKE_WORD", raising=False)
    assert not re.search(
        r"\b" + wake.wake_pattern() + r"\b", "Hey Friday, what's up", re.I
    )
    assert re.search(r"\b" + wake.wake_pattern() + r"\b", "Hey Ved, what's up", re.I)


def test_old_friday_wake_word_env_still_works(monkeypatch):
    monkeypatch.delenv("VED_WAKE_WORD", raising=False)
    monkeypatch.setenv("FRIDAY_WAKE_WORD", "Computer")
    assert wake.wake_word() == "Computer"
