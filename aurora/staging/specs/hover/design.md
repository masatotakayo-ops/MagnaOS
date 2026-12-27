# Implementation Plan: Hover

**Branch**: `hover` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Hover's guard as a second opinion that may only tighten.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: the Hover public interface, pinned

**Storage**: none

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

- built `aurora_contracts/adapters/hover.py:Hover.opinion(self, step)`
- built `aurora_contracts/adapters/base.py:Adapter.call(self, p, op_name, desktop, args=None, approval=None, **checks)`
- to build `services/hover.py:load_judge(path)`

## Data

- Verdicts: Allow, Confirm, Block; anything else is Block

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| Hover errors or answers oddly | block | to build: event `hover.failed`; seen by: admin | `test_adapters.py::test_hover_only_tightens` |
| Its Allow is read as permission | the gate takes the stricter verdict | to build: event `hover.overruled`; seen by: admin | `test_permissions.py::test_outside_opinion_only_tightens` |
| Non English risky words pass its rules | effect class decides, not words | to build: event `decision.needed`; seen by: approver | `todo test_german_send_still_held` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/hover.py` 23 lines, `aurora_contracts/adapters/base.py` 92 lines.
- To build: about 120 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_adapters.py::test_hover_only_tightens`, `test_permissions.py::test_outside_opinion_only_tightens`.
2. To write first, each failing before its code exists:
   - `todo test_german_send_still_held`: plant 'Non English risky words pass its rules'; expect: effect class decides, not words
3. Live: Lift the judge code at the pinned commit.
