from __future__ import annotations

import os
import re
from enum import Enum
from typing import Set


class InterruptIntent(Enum):
    """
    Classification outcome for a user's utterance relative to agent speech.

    - IGNORE: Passive backchannel like "yeah/ok/hmm" while the agent is speaking.
    - INTERRUPT: Explicit interruption like "stop/wait/no" while the agent is speaking.
    - NORMAL_INPUT: Ordinary user input when the agent is silent.
    """

    IGNORE = "ignore"
    INTERRUPT = "interrupt"
    NORMAL_INPUT = "normal_input"


_DEFAULT_IGNORE_WORDS = "yeah,ok,okay,hmm,uh-huh,right"
_DEFAULT_STOP_WORDS = "stop,wait,no,hold on,cancel"

_TOKEN_PATTERN = re.compile(r"\w+", flags=re.UNICODE)


def _split_tokens(text: str) -> list[str]:
    """Split text into 'word' tokens using non-word characters as separators."""
    return _TOKEN_PATTERN.findall(text)


def _load_words_from_env(env_var: str, default_csv: str) -> Set[str]:
    """
    Load a comma-separated list from environment and return a set of word tokens.

    - Reads env var `env_var`, falling back to `default_csv` if not set.
    - Splits by commas into entries, trims and lowercases each entry.
    - Each entry is further split into tokens using non-word separators.
    - Returns a set[str] of tokens.
    """
    raw = os.environ.get(env_var, default_csv)
    words: set[str] = set()
    for entry in raw.split(","):
        entry = entry.strip().lower()
        if not entry:
            continue
        for tok in _split_tokens(entry):
            if tok:
                words.add(tok)
    return words


def load_ignore_words() -> Set[str]:
    """
    Load ignore words from LIVEKIT_IGNORE_WORDS (CSV), defaulting to:
    "yeah,ok,okay,hmm,uh-huh,right".

    Returns a set[str] of lowercased tokens. Intended for passive backchannels.
    """
    return _load_words_from_env("LIVEKIT_IGNORE_WORDS", _DEFAULT_IGNORE_WORDS)


def load_stop_words() -> Set[str]:
    """
    Load stop words from LIVEKIT_STOP_WORDS (CSV), defaulting to:
    "stop,wait,no,hold on,cancel".

    Returns a set[str] of lowercased tokens. Intended for explicit interruptions.
    """
    return _load_words_from_env("LIVEKIT_STOP_WORDS", _DEFAULT_STOP_WORDS)


def classify_interrupt(text: str, *, agent_speaking: bool) -> InterruptIntent:
    """
    Decide whether a user utterance should be treated as:

    - InterruptIntent.IGNORE: passive backchannel (e.g., "yeah/ok/hmm") while the agent is speaking
    - InterruptIntent.INTERRUPT: real interruption (e.g., "stop/wait/no") while the agent is speaking
    - InterruptIntent.NORMAL_INPUT: ordinary input when the agent is silent

    Behavior:
    - Normalize text by stripping whitespace and lowercasing. Split into word tokens using
      non-word characters as separators.
    - If there are no tokens:
        - If agent_speaking is True → return InterruptIntent.IGNORE
        - Else → return InterruptIntent.NORMAL_INPUT
    - If agent_speaking is True:
        - If any token is in the STOP words set → return InterruptIntent.INTERRUPT
        - If the number of tokens is ≤ 3 and all tokens are in the IGNORE words set →
          return InterruptIntent.IGNORE
        - Otherwise → return InterruptIntent.INTERRUPT
    - If agent_speaking is False:
        - Always return InterruptIntent.NORMAL_INPUT

    Note: This module is pure logic; it does not import any LiveKit classes.
    """
    normalized = text.strip().lower()
    tokens = _split_tokens(normalized)

    if not tokens:
        return InterruptIntent.IGNORE if agent_speaking else InterruptIntent.NORMAL_INPUT

    if agent_speaking:
        stop_words = load_stop_words()
        if any(tok in stop_words for tok in tokens):
            return InterruptIntent.INTERRUPT

        ignore_words = load_ignore_words()
        if len(tokens) <= 3 and all(tok in ignore_words for tok in tokens):
            return InterruptIntent.IGNORE

        return InterruptIntent.INTERRUPT

    return InterruptIntent.NORMAL_INPUT


