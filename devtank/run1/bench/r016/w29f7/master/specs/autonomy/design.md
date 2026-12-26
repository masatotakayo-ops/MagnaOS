# Implementation Plan: Earned autonomy

**Kind**: service | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: autonomy, agents

**Architecture**: "Earned autonomy"

## Summary

Trust rises only with a verified record.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: ledger, job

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

### To build (proposed, not written yet)

- GET /agents/{id}/trust
- PUT /agents/{id}/trust (owner only)
- hook: next_trust after each verify

## Data

Trust level per agent and per routine (propose, review, report) and a counter of verified jobs with no correction.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Checker passes a wrong result | a later revert drops one level |
| 2 | Counter lost in a restart | recomputed from the Ledger |
| 3 | Agent asks to raise its own level | refused: only a person with the role |

## Cost

- Build: about 250 lines of new production code (estimate by judgment, not measured)
- Run: Negligible: a table per agent
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_adapters.py`; `tests/test_budget.py`; `tests/test_hands.py`; `tests/test_job.py`; `tests/test_slice_carried.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Checker passes a wrong result | a later revert drops one level | to write or confirm |
| 2 | Inject: Counter lost in a restart | recomputed from the Ledger | to write or confirm |
| 3 | Inject: Agent asks to raise its own level | refused: only a person with the role | to write or confirm |


## Project Structure

- `aurora_contracts/job.py`

## Complexity Tracking

No constitution violation to justify.
