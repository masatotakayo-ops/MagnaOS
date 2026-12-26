# Implementation Plan: Work Ledger

**Kind**: service | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: ledger, activity

**Architecture**: "Work Ledger"

## Summary

Signed record of who did what, with evidence.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: job, events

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

- `aurora_slice/ledger.py:16` `encode`(v)
- `aurora_slice/ledger.py:29` `flatten`(name, obj)
- `aurora_slice/ledger.py:43` `files`(root)
- `aurora_slice/ledger.py:53` `replay`(entries)
- `aurora_slice/ledger.py:62` `WorkLedger` methods: emit, snapshot, commit, feed, watch, watch_files
- `aurora_slice/ledger.py:191` `behind_by_one`(folder, entries, problems)
- `aurora_slice/ledger.py:197` `check_folder`(folder, pub, state)
- `aurora_slice/witness.py:10` `Witness` methods: note, problems
- `aurora_slice/verify.py:8` `main`(argv)
- `aurora_slice/restore.py:7` `table`(state, name)
- `aurora_slice/restore.py:11` `who`(d)
- `aurora_slice/restore.py:14` `job`(state, jid, ledger)
- `aurora_slice/restore.py:23` `load`(s, state)
- `aurora_contracts/events.py:9` `BadEvent`
- `aurora_contracts/events.py:34` `check_payload`(event_type, data)
- `aurora_contracts/events.py:50` `plays`(event_type, quiet)
- `aurora_contracts/events.py:58` `Ledger` methods: emit, check, head
- `aurora_contracts/events.py:93` `hmac_keys`(secret)

### To build (proposed, not written yet)

- GET /ledger?after=seq
- POST /ledger/verify
- export: signed JSON lines
- mirror to the Buzz relay audit log

## Data

Append-only hash chain of events and ledger.state entries, Ed25519 signed, with a head file; witness notes (count, head) on a second machine. Production key in the server key store, mode 0600 today.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Older signed head restored | witness refuses a head behind its count |
| 2 | ledger.key stolen | witness on another account; one invented entry still passes (open) |
| 3 | Disk full on append | the effect is refused: no record, no act |
| 4 | Torn last line after a crash | verify reports it; restore stops at the last valid entry |

## Cost

- Build: about 300 lines of new production code (estimate by judgment, not measured)
- Run: Disk grows with every state change; size per job not measured
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_adapters.py`; `tests/test_budget.py`; `tests/test_drift.py`; `tests/test_events.py`; `tests/test_hands.py`; `tests/test_l3.py`; `tests/test_r13.py`; `tests/test_slice.py`; `tests/test_witness.py`; `tests/test_worker_port.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Older signed head restored | witness refuses a head behind its count | to write or confirm |
| 2 | Inject: ledger.key stolen | witness on another account; one invented entry still passes (open) | to write or confirm |
| 3 | Inject: Disk full on append | the effect is refused: no record, no act | to write or confirm |
| 4 | Inject: Torn last line after a crash | verify reports it; restore stops at the last valid entry | to write or confirm |


## Project Structure

- `aurora_slice/ledger.py`
- `aurora_slice/witness.py`
- `aurora_slice/verify.py`
- `aurora_slice/restore.py`
- `aurora_contracts/events.py`

## Complexity Tracking

No constitution violation to justify.
