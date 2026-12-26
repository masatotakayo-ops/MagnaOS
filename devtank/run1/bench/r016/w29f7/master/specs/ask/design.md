# Implementation Plan: Ask

**Kind**: service | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: ask, voice, languages

**Architecture**: "Ask as one place to reach all of them"

## Summary

One place to ask for anything.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: job, settings, engines

**Storage**: see Data

**Testing**: pytest; smoke test against the staging stack

**Target Platform**: Linux server; Docker staging on the owner's Mac and in the cloud through G5

**Project Type**: service outside the adopted parts

**Constraints**: no fork of an adopted core; data stays on the server; every effect passes the gate

**Scale/Scope**: one workspace

## Constitution Check

- Operable by asking: each proposed interface needs an Ask phrase before release (to write).
- Adopt first: no adopted part provides this whole service.
- One safety gate: effects pass the gate before the component sees them.
- Test first: the rows marked to write or confirm are written before the code.

## Interfaces

### Built (functions and classes in the master)

- `aurora_contracts/ask.py:13` `minutes`(text)
- `aurora_contracts/ask.py:25` `intent`(text)
- `aurora_contracts/ask.py:41` `Ask` methods: request, undo
- `aurora_slice/core.py:20` `load_story`(path)
- `aurora_slice/core.py:27` `channel_of`(group)
- `aurora_slice/core.py:30` `Board`
- `aurora_slice/core.py:35` `DraftBridge`
- `aurora_slice/core.py:56` `operation`(fn)
- `aurora_slice/core.py:69` `Slice` methods: recover, save_state, noca_mock, noca_mock, airgapped, fenced, cloud_model, agent_for, buzz, pattern, ask, agent_of, answer_mode, approvable, set_worker_requests, retry, approve, deny, cancel, source, verify, say, status

### To build (proposed, not written yet)

- POST /ask {text, desktop} -> reply or job
- stream of steps over the event feed
- voice: LiveKit agent posts the transcript to /ask

## Data

Conversation turns per person and desktop; the closed list of setting intents.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Text not understood | nothing changes and the reply says so |
| 2 | Model returns an unlisted setting | the settings contract refuses it |
| 3 | Instruction hidden in a quoted document | treated as data; holds still apply |
| 4 | Model server down | the grammar floor still answers settings; other asks are queued |

## Cost

- Build: about 900 lines of new production code (estimate by judgment, not measured)
- Run: Model memory dominates; a local 9B model ran about 57 tokens per second on the owner's M4 Max
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_ask.py`; `tests/test_budget.py`; `tests/test_evidence.py`; `tests/test_hands.py`; `tests/test_l3.py`; `tests/test_l3_budget.py`; `tests/test_l3_themes.py`; `tests/test_r13.py`; `tests/test_r14.py`; `tests/test_slice.py`; `tests/test_witness.py`; `tests/test_worker_port.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Text not understood | nothing changes and the reply says so | to write or confirm |
| 2 | Inject: Model returns an unlisted setting | the settings contract refuses it | to write or confirm |
| 3 | Inject: Instruction hidden in a quoted document | treated as data; holds still apply | to write or confirm |
| 4 | Inject: Model server down | the grammar floor still answers settings; other asks are queued | to write or confirm |


## Project Structure

- `aurora_contracts/ask.py`
- `aurora_slice/core.py`

## Complexity Tracking

No constitution violation to justify.
