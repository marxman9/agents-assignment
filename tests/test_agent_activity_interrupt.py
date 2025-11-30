import types

import pytest

from livekit.agents.stt.stt import SpeechData, SpeechEvent, SpeechEventType
from livekit.agents.voice.agent_activity import AgentActivity


@pytest.fixture(autouse=True)
def _clear_interrupt_env(monkeypatch: pytest.MonkeyPatch) -> None:
    # Ensure classification uses default word lists
    monkeypatch.delenv("LIVEKIT_IGNORE_WORDS", raising=False)
    monkeypatch.delenv("LIVEKIT_STOP_WORDS", raising=False)


class _FakeOptions:
    def __init__(self) -> None:
        self.allow_interruptions = True
        self.false_interruption_timeout = None
        self.resume_false_interruption = False


class _FakeSession:
    def __init__(self) -> None:
        self.options = _FakeOptions()
        self.turn_detection = None
        self._user_input_transcribed_called = 0

    def _user_input_transcribed(self, _event: object) -> None:
        self._user_input_transcribed_called += 1


class _FakeAgent:
    def __init__(self) -> None:
        self.llm = None
        self.turn_detection = None
        self.allow_interruptions = True
        self.vad = None
        self.stt = None
        self.min_endpointing_delay = 0.0
        self.max_endpointing_delay = 0.0


def _make_activity_with_counter() -> tuple[AgentActivity, dict[str, int]]:
    agent = _FakeAgent()
    session = _FakeSession()
    activity = AgentActivity(agent, session)

    # Simulate that the agent is currently speaking and allows interruptions
    activity._current_speech = types.SimpleNamespace(
        interrupted=False,
        allow_interruptions=True,
    )

    calls = {"n": 0}

    # Patch the interruption method to count invocations
    def _count_interrupt_call() -> None:
        calls["n"] += 1

    activity._interrupt_by_audio_activity = _count_interrupt_call  # type: ignore[assignment]
    return activity, calls


def test_on_interim_transcript_backchannel_no_interrupt() -> None:
    activity, calls = _make_activity_with_counter()

    ev = SpeechEvent(
        type=SpeechEventType.INTERIM_TRANSCRIPT,
        alternatives=[SpeechData(language="en", text="yeah")],
    )

    # speaking=True to avoid scheduling any timers in the code path
    activity.on_interim_transcript(ev, speaking=True)

    assert calls["n"] == 0, "backchannel 'yeah' should not trigger interruption"


def test_on_interim_transcript_stop_triggers_interrupt_once() -> None:
    activity, calls = _make_activity_with_counter()

    ev = SpeechEvent(
        type=SpeechEventType.INTERIM_TRANSCRIPT,
        alternatives=[SpeechData(language="en", text="no stop")],
    )

    activity.on_interim_transcript(ev, speaking=True)

    assert calls["n"] == 1, "'no stop' should trigger exactly one interruption call"


