# Implementation Plan: Work Ledger

**Branch**: `ledger` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Signed, hash-chained record of every step; the single source for Activity, Decide, and audit.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Ed25519 (ours), optional outside witness; Buzz audit log is the planned second copy

**Storage**: ledger.jsonl, head.json, ledger.key (mode 600)

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

No violation of the constitution to justify.

## Interfaces

- built `aurora_slice/ledger.py:WorkLedger.emit(self, event_type, actor, desktop, job=None, data=None, ts=0.0)`
- built `aurora_slice/ledger.py:WorkLedger.commit(self, by, op)`
- built `aurora_slice/ledger.py:check_folder(folder, pub=None, state=False)`
- built `aurora_slice/witness.py:Witness.note(self, count, head)`
- built `aurora_contracts/events.py:Ledger.check(self, head=None)`
- to build `services/ledger.py:WorkLedger.export(self, since, classes)`
- to build `services/ledger.py:WorkLedger.rotate_key(self, new_key)`
- to build `services/ledger.py:mirror_to_buzz(entry, relay)`

## Data

- Entry fields: seq, type, ts, actor, desktop, job, data, prev, sig
- Head record: count, head hash, signature; witness holds the same notes on another account

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| An entry is edited, removed, or reordered | the ledger refuses to open | now: health `slice`; seen by: operator | `test_slice.py::test_tamper_suite_refuses_all` |
| An older copy is put back | the witness refuses start | now: start `aurora_slice/ledger.py:WorkLedger.__init__`; seen by: operator | `test_witness.py::test_the_slice_refuses_to_start_on_a_rolled_back_ledger` |
| Power loss leaves a torn line | refused, a person repairs | now: start `aurora_slice/ledger.py:WorkLedger.__init__`; seen by: operator | `test_r13.py::test_a_torn_ledger_line_is_refused` |
| The signing key is stolen | witness limits rollback only; rotation is not built | to build: alarm `ledger_signed_by_unknown_host`; seen by: owner | `todo test_key_rotation` |

## Cost

- Running: ledger_emit 4.8 ms and a full check of 100 entries 398 ms (pure Python Ed25519); the check grows linearly, so checkpointed verification is needed before large ledgers.
- Already written (shared files are counted in each design that uses them): `aurora_slice/ledger.py` 235 lines, `aurora_slice/witness.py` 64 lines, `aurora_contracts/events.py` 96 lines.
- To build: about 300 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_slice.py::test_tamper_suite_refuses_all`, `test_witness.py::test_the_slice_refuses_to_start_on_a_rolled_back_ledger`, `test_r13.py::test_a_torn_ledger_line_is_refused`.
2. To write first, each failing before its code exists:
   - `todo test_key_rotation`: plant 'The signing key is stolen'; expect: witness limits rollback only; rotation is not built
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
