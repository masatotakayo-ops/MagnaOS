# Implementation Plan: Decide

**Kind**: service | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: decide

**Architecture**: "Decide"

## Summary

One queue of everything waiting on a person.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: gate, job, events, groups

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

- `aurora_contracts/gate.py:8` `Held`
- `aurora_contracts/gate.py:13` `digest`(op, args)
- `aurora_contracts/gate.py:16` `Gate` methods: verdict, pass_through, approve
- `aurora_slice/core.py:20` `load_story`(path)
- `aurora_slice/core.py:27` `channel_of`(group)
- `aurora_slice/core.py:30` `Board`
- `aurora_slice/core.py:35` `DraftBridge`
- `aurora_slice/core.py:56` `operation`(fn)
- `aurora_slice/core.py:69` `Slice` methods: recover, save_state, noca_mock, noca_mock, airgapped, fenced, cloud_model, agent_for, buzz, pattern, ask, agent_of, answer_mode, approvable, set_worker_requests, retry, approve, deny, cancel, source, verify, say, status

### To build (proposed, not written yet)

- GET /decide?approver=
- POST /decide/{item}/approve, /deny
- react: thumbs up on a Buzz approval message
- POST /decide/{item}/undo

## Data

Item (id, job, kind: hold, offer, budget, review, meeting; effect digest, evidence, approvers, expiry, undo window). Items are derived from Ledger entries.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Approver is the requester | refused by may_approve for held effects |
| 2 | Payload changes after approval | approval is bound to the digest of the exact bytes |
| 3 | Item never answered | stays held; nothing is sent |
| 4 | Reaction from a stranger | signature and clearance checked before it resolves |

## Cost

- Build: about 600 lines of new production code (estimate by judgment, not measured)
- Run: Part of the aurora process
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_adapters.py`; `tests/test_budget.py`; `tests/test_evidence.py`; `tests/test_front.py`; `tests/test_hands.py`; `tests/test_identity.py`; `tests/test_l3.py`; `tests/test_l3_budget.py`; `tests/test_l3_themes.py`; `tests/test_permissions.py`; `tests/test_r13.py`; `tests/test_r14.py`; `tests/test_settings.py`; `tests/test_slice.py`; `tests/test_slice_carried.py`; `tests/test_witness.py`; `tests/test_worker_port.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Approver is the requester | refused by may_approve for held effects | to write or confirm |
| 2 | Inject: Payload changes after approval | approval is bound to the digest of the exact bytes | to write or confirm |
| 3 | Inject: Item never answered | stays held; nothing is sent | to write or confirm |
| 4 | Inject: Reaction from a stranger | signature and clearance checked before it resolves | to write or confirm |


## Project Structure

- `aurora_contracts/gate.py`
- `aurora_slice/core.py`

## Complexity Tracking

No constitution violation to justify.
