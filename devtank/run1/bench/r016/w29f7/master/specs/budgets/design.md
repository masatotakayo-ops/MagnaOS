# Implementation Plan: Budget Economy

**Kind**: service | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: budgets

**Architecture**: "Budget Economy"

## Summary

Budget per job, agent, and desktop, with a warning at 80 percent.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: job, ledger, decide, models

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

- `aurora_contracts/job.py:20` `BadMove`
- `aurora_contracts/job.py:24` `Step`
- `aurora_contracts/job.py:29` `Job` methods: start, step, hold, suspend, unsuspend, release, retry, submit, check, cancel, give_up, afford, spend
- `aurora_contracts/job.py:162` `next_trust`(level, verified_without_correction, failed_or_reverted, needed)
- `aurora_slice/core.py:20` `load_story`(path)
- `aurora_slice/core.py:27` `channel_of`(group)
- `aurora_slice/core.py:30` `Board`
- `aurora_slice/core.py:35` `DraftBridge`
- `aurora_slice/core.py:56` `operation`(fn)
- `aurora_slice/core.py:69` `Slice` methods: recover, save_state, noca_mock, noca_mock, airgapped, fenced, cloud_model, agent_for, buzz, pattern, ask, agent_of, answer_mode, approvable, set_worker_requests, retry, approve, deny, cancel, source, verify, say, status

### To build (proposed, not written yet)

- GET /budgets?desktop=
- PUT /budgets/{desktop|agent|job}
- POST /budgets/{job}/raise -> stopped job continues
- read AgentVerse GET /api/usage/export.csv

## Data

Limit and spend per job, agent, and desktop in money and model requests; spend entries in the Ledger with a reference so a retry is not charged twice.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Cost unknown before the run | today a flat mock number; a real price needs the model gate |
| 2 | Raise does not restart the job | the follow-up named at G3; test below |
| 3 | Spend from another engine missed | reconcile with the AgentVerse usage export |
| 4 | Daily limit hit | new turns stop until midnight unless raised |

## Cost

- Build: about 350 lines of new production code (estimate by judgment, not measured)
- Run: Negligible
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_adapters.py`; `tests/test_budget.py`; `tests/test_evidence.py`; `tests/test_hands.py`; `tests/test_job.py`; `tests/test_l3.py`; `tests/test_l3_budget.py`; `tests/test_l3_themes.py`; `tests/test_r13.py`; `tests/test_r14.py`; `tests/test_slice.py`; `tests/test_slice_carried.py`; `tests/test_witness.py`; `tests/test_worker_port.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Cost unknown before the run | today a flat mock number; a real price needs the model gate | to write or confirm |
| 2 | Inject: Raise does not restart the job | the follow-up named at G3; test below | to write or confirm |
| 3 | Inject: Spend from another engine missed | reconcile with the AgentVerse usage export | to write or confirm |
| 4 | Inject: Daily limit hit | new turns stop until midnight unless raised | to write or confirm |


## Project Structure

- `aurora_contracts/job.py`
- `aurora_slice/core.py`

## Complexity Tracking

No constitution violation to justify.
