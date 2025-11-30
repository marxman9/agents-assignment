import pytest

from livekit.agents.voice.interrupt_intent import (
    InterruptIntent,
    classify_interrupt,
)


@pytest.fixture(autouse=True)
def _clear_interrupt_env(monkeypatch: pytest.MonkeyPatch) -> None:
    # Ensure tests use default word lists, not environment overrides
    monkeypatch.delenv("LIVEKIT_IGNORE_WORDS", raising=False)
    monkeypatch.delenv("LIVEKIT_STOP_WORDS", raising=False)


def test_agent_speaking_ignore_single_word() -> None:
    assert classify_interrupt("yeah", agent_speaking=True) is InterruptIntent.IGNORE


def test_agent_speaking_ignore_two_words() -> None:
    assert classify_interrupt("okay hmm", agent_speaking=True) is InterruptIntent.IGNORE


def test_agent_speaking_interrupt_stop_words() -> None:
    assert classify_interrupt("no stop", agent_speaking=True) is InterruptIntent.INTERRUPT


def test_agent_speaking_interrupt_mixed_with_stop() -> None:
    # Includes a stop word "wait" → should interrupt
    assert (
        classify_interrupt("yeah wait a second", agent_speaking=True)
        is InterruptIntent.INTERRUPT
    )


def test_agent_silent_backchannel_is_normal_input() -> None:
    assert classify_interrupt("yeah", agent_speaking=False) is InterruptIntent.NORMAL_INPUT


def test_agent_silent_stop_is_normal_input() -> None:
    assert classify_interrupt("no stop", agent_speaking=False) is InterruptIntent.NORMAL_INPUT


