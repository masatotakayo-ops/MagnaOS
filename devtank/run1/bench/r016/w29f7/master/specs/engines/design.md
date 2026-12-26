# Implementation Plan: AURORA engine and model gate

**Kind**: service | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: engines, models

**Architecture**: "A seventh engine"

## Summary

The company's own model behind one gate.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: gate, budgets, airgap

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

- `aurora_slice/worker_answer.py:11` `phrase`(text)
- `aurora_slice/worker_answer.py:19` `why_not`(mode, calls, scope)
- `aurora_slice/worker_answer.py:31` `PolicedNoca` methods: call

### To build (proposed, not written yet)

- POST /v1/chat/completions (model gate, OpenAI shape)
- MODEL_URL setting: stand-in here, Ollama on the Mac, server model later
- per desktop: cloud allowed for unclassified only

## Data

Model list, per-desktop routing, keys held by the server and added by the gate.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Cloud model asked for classified text | refused before the request leaves |
| 2 | Model server slow or down | job waits; the person sees it |
| 3 | Air-gapped on | only local hosts reachable (egress fence) |
| 4 | Key shows in a prompt or log | keys are added at the gate and never returned |

## Cost

- Build: about 500 lines of new production code (estimate by judgment, not measured)
- Run: Server model needs a GPU; not measured here
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_r14.py`; `tests/test_worker_answer.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Cloud model asked for classified text | refused before the request leaves | to write or confirm |
| 2 | Inject: Model server slow or down | job waits; the person sees it | to write or confirm |
| 3 | Inject: Air-gapped on | only local hosts reachable (egress fence) | to write or confirm |
| 4 | Inject: Key shows in a prompt or log | keys are added at the gate and never returned | to write or confirm |


## Project Structure

- `aurora_slice/worker_answer.py`

## Complexity Tracking

No constitution violation to justify.
