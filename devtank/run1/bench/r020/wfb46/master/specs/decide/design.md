# Implementation Plan: Decide

**Branch**: `decide` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

One queue of everything waiting on a person, with evidence, who may approve, and an undo window.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Safety gate, budgets, job model

**Storage**: Ledger events decision.needed and decision.done

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

Warn at 80 or past 80 percent is recorded as an owner confirmation still open on the board.

## Interfaces

- built `aurora_slice/core.py:Slice.approve(self, item_id, approver)`
- built `aurora_slice/core.py:Slice.deny(self, item_id, approver)`
- built `aurora_slice/core.py:Slice.approvable(self, item_id)`
- built `aurora_contracts/gate.py:Gate.approve(self, item_id, approver)`
- built `aurora_contracts/permissions.py:may_approve(approver, requester_id, effect, desktop)`
- to build `services/decide.py:Queue.items(self, principal)`
- to build `services/decide.py:Queue.expire(self, now)`
- to build `services/decide.py:Queue.undo(self, item_id, principal)`
- to build `services/decide.py:Queue.add_from(self, source, evidence)`

## Data

- Item: id, job, title, body, kind, source, effect, desktop, requester, owner, digest, labels, undo window

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| The wrong person approves | refused, the item stays, and the try is one signed policy.block entry | now: event `policy.block` in `aurora_slice/core.py:Slice.refused_try`; seen by: admin | `test_slice.py::test_who_may_not_approve` |
| A refused try leaves no trace | every refused approve and deny is one signed policy.block entry naming the person | now: event `policy.block` in `aurora_slice/core.py:Slice.refused_try`; seen by: admin | `test_refusals.py::test_every_refused_try_is_one_signed_entry` |
| A signed-in person floods refused tries | no limit today: each try is a kept entry and the health check slows with the Ledger (open decision) | to build: event `ledger.refusals_flooding`; seen by: admin | `todo test_refusal_flood` |
| One yes is used twice | the token is popped on first use | now: refusal `aurora_slice/core.py:Slice.approve`; seen by: caller | `test_slice_carried.py::test_an_approval_is_spent_once` |
| The job dies while an item is open | the held effect cannot be released | now: refusal `aurora_slice/core.py:Slice.approve`; seen by: caller | `test_r14.py::test_a_dead_jobs_held_effects_cannot_be_released` |
| An item waits past its undo or expiry time | no expiry is built yet; expiry must deny, never allow | to build: event `decision.expired`; seen by: approver | `todo test_expiry_denies` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_slice/core.py` 863 lines, `aurora_contracts/gate.py` 62 lines, `aurora_contracts/permissions.py` 145 lines.
- To build: about 350 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_slice.py::test_who_may_not_approve`, `test_refusals.py::test_every_refused_try_is_one_signed_entry`, `test_slice_carried.py::test_an_approval_is_spent_once`, `test_r14.py::test_a_dead_jobs_held_effects_cannot_be_released`.
2. To write first, each failing before its code exists:
   - `todo test_refusal_flood`: plant 'A signed-in person floods refused tries'; expect: no limit today: each try is a kept entry and the health check slows with the Ledger (open decision)
   - `todo test_expiry_denies`: plant 'An item waits past its undo or expiry time'; expect: no expiry is built yet; expiry must deny, never allow
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
