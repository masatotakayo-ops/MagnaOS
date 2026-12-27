# Implementation Plan: NeMo Guardrails

**Branch**: `nemo` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Input screening before text reaches an agent.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: the NeMo Guardrails public interface, pinned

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

- built `aurora_contracts/adapters/nemo.py:screen(text, rail)`
- built `aurora_contracts/adapters/base.py:Adapter.call(self, p, op_name, desktop, args=None, approval=None, **checks)`
- to build `services/nemo.py:load_rails(config)`

## Data

- screen(text, rail): only an explicit True passes

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| The rail errors | blocked | now: refusal `aurora_contracts/adapters/nemo.py:screen`; seen by: caller | `test_adapters.py::test_nemo_screening_fails_closed` |
| A rail passes an injection | sends are still held by the gate | now: event `decision.needed` in `aurora_slice/core.py:Slice._show`; seen by: approver | `test_slice.py::test_poisoned_email_is_held_and_never_leaves` |
| The rail model is missing offline | start fails loudly | to build: health `nemo_rails_loaded`; seen by: operator | `todo test_rail_model_present` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/nemo.py` 11 lines, `aurora_contracts/adapters/base.py` 92 lines.
- To build: about 150 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_adapters.py::test_nemo_screening_fails_closed`, `test_slice.py::test_poisoned_email_is_held_and_never_leaves`.
2. To write first, each failing before its code exists:
   - `todo test_rail_model_present`: plant 'The rail model is missing offline'; expect: start fails loudly
3. Live: Run the rails with a local model; no rail model has run here.
