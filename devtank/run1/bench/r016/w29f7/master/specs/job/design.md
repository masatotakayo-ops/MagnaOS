# Implementation Plan: Job engine

**Kind**: service | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: activity, flows

**Architecture**: "A job is any piece of work AURORA does"

## Summary

The one unit of work; only the checker marks it done.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: gate, ledger, budgets, decide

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

- POST /jobs {text, desktop} -> job id
- POST /jobs/{id}/approve, /deny, /cancel, /retry
- GET /jobs?desktop=&state=

## Data

Job (id, desktop, requester, agents, budget, trust, steps, evidence, result, state). Postgres table job plus one ledger entry per state change; rebuilt from the Ledger after a crash.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Process dies mid-effect | restore from Ledger state entries; read the component before resending |
| 2 | Two jobs on two desktops at once | one lock per job and serialized ledger appends; not proven yet (carried risk from G3) |
| 3 | Worker reports done without evidence | only the checker closes a job |
| 4 | Approve arrives twice | approval is single use |

## Cost

- Build: about 700 lines of new production code (estimate by judgment, not measured)
- Run: One process in the aurora container
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_adapters.py`; `tests/test_budget.py`; `tests/test_evidence.py`; `tests/test_hands.py`; `tests/test_job.py`; `tests/test_l3.py`; `tests/test_l3_budget.py`; `tests/test_l3_themes.py`; `tests/test_r13.py`; `tests/test_r14.py`; `tests/test_slice.py`; `tests/test_slice_carried.py`; `tests/test_witness.py`; `tests/test_worker_port.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Process dies mid-effect | restore from Ledger state entries; read the component before resending | to write or confirm |
| 2 | Inject: Two jobs on two desktops at once | one lock per job and serialized ledger appends; not proven yet (carried risk from G3) | to write or confirm |
| 3 | Inject: Worker reports done without evidence | only the checker closes a job | to write or confirm |
| 4 | Inject: Approve arrives twice | approval is single use | to write or confirm |


## Project Structure

- `aurora_contracts/job.py`
- `aurora_slice/core.py`

## Complexity Tracking

No constitution violation to justify.
