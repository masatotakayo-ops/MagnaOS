# Implementation Plan: Event feed and interface

**Kind**: service | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: events, fidelity, scapes

**Architecture**: "The event contract"

## Summary

The interface plays exactly what the engine emits.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: ledger, identity, tauri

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

- `aurora_contracts/events.py:9` `BadEvent`
- `aurora_contracts/events.py:34` `check_payload`(event_type, data)
- `aurora_contracts/events.py:50` `plays`(event_type, quiet)
- `aurora_contracts/events.py:58` `Ledger` methods: emit, check, head
- `aurora_contracts/events.py:93` `hmac_keys`(secret)
- `aurora_slice/server.py:18` `page`(mockup)
- `aurora_slice/server.py:31` `make`(port, story, folder)

### To build (proposed, not written yet)

- GET /events stream (server-sent events) from the Ledger feed
- GET / the Design Master screens plus bridge.js

## Data

No own data: the closed event catalog in aurora_contracts/data/events.json.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Unknown event type | BadEvent; not sent |
| 2 | Client reconnects | resume from the last seq |
| 3 | Event for a desktop the viewer cannot see | filtered by the principal |
| 4 | Restyle drifts from the mockup | screen captures compared before release |

## Cost

- Build: about 3000 lines of new production code (estimate by judgment, not measured)
- Run: Static files plus one stream per client
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_adapters.py`; `tests/test_budget.py`; `tests/test_drift.py`; `tests/test_events.py`; `tests/test_front.py`; `tests/test_l3.py`; `tests/test_l3_budget.py`; `tests/test_l3_themes.py`; `tests/test_r13.py`; `tests/test_r14.py`; `tests/test_slice.py`; `tests/test_witness.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Unknown event type | BadEvent; not sent | to write or confirm |
| 2 | Inject: Client reconnects | resume from the last seq | to write or confirm |
| 3 | Inject: Event for a desktop the viewer cannot see | filtered by the principal | to write or confirm |
| 4 | Inject: Restyle drifts from the mockup | screen captures compared before release | to write or confirm |


## Project Structure

- `aurora_contracts/events.py`
- `aurora_slice/server.py`

## Complexity Tracking

No constitution violation to justify.
