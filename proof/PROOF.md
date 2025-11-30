# Interrupt intent proof (logs + steps)

This repository contains intelligent interruption handling:

- Passive backchannels like "yeah/ok/hmm" while the agent is speaking are ignored (no pause/stop).
- Clear interrupt words like "stop/wait/no" interrupt the agent as before.
- When the agent is silent, all inputs (including "yeah") are treated as normal user input.

## How to reproduce (recommended)

1) Use the basic voice agent with Deepgram STT, OpenAI LLM, and Cartesia TTS.

2) Ensure your .env has:

```
LIVEKIT_URL=...
LIVEKIT_API_KEY=...
LIVEKIT_API_SECRET=...
DEEPGRAM_API_KEY=...
OPENAI_API_KEY=...
CARTESIA_API_KEY=...
```

3) From the examples folder, run (Windows PowerShell, Python 3.13):

```powershell
cd "X:\salescode ai\agents-assignment-main\examples"
py -3.13 .\voice_agents\basic_agent.py dev
```

4) In a LiveKit client (Agents Playground or your app), connect to the running worker.

5) While the agent is speaking, say:

- "yeah" → Agent keeps talking; no pause/interrupt.
- "stop" → Agent pauses/stops and listens.

6) When the agent is silent, say:

- "yeah" → Agent treats it as normal input and responds.

## Unit test evidence

These tests validate the core logic:

- `tests/test_interrupt_intent.py`
- `tests/test_agent_activity_interrupt.py`

Run:

```powershell
cd "X:\salescode ai\agents-assignment-main"
pytest -q
```

Expected:

- "yeah" while speaking → classified as IGNORE, `_interrupt_by_audio_activity()` NOT called
- "no stop" while speaking → classified as INTERRUPT, `_interrupt_by_audio_activity()` called exactly once

## Notes

- No new external libraries were added; requirements unchanged.


