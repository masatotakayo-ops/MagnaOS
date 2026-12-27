# Implementation Plan: Earned autonomy

**Branch**: `autonomy` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Trust per agent and routine: Propose, Act with review, Act and report.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Job model, Ledger

**Storage**: derived from verify.pass and verify.fail events; never stored as a free value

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

- built `aurora_contracts/job.py:next_trust(level, verified_without_correction, failed_or_reverted, needed=5)`
- to build `services/autonomy.py:level_of(ledger, agent, desktop)`
- to build `services/autonomy.py:offer_takeover(ledger, pattern)`
- to build `services/autonomy.py:apply(job, level)`

## Data

- Inputs: verified jobs without human correction, failed checks, reverted changes; threshold 5

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A failed check follows a good run | one level down | to build: event `autonomy.lowered`; seen by: owner | `test_job.py::test_trust_ladder` |
| An agent writes its own record | level is computed from signed checker events only | to build: event `autonomy.record_refused`; seen by: admin | `todo test_level_from_ledger` |
| High trust releases a held effect | trust never changes the gate's HOLD set | to build: check `trust_released_hold`; seen by: admin | `todo test_trust_never_relaxes_gate` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/job.py` 169 lines.
- To build: about 200 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_job.py::test_trust_ladder`.
2. To write first, each failing before its code exists:
   - `todo test_level_from_ledger`: plant 'An agent writes its own record'; expect: level is computed from signed checker events only
   - `todo test_trust_never_relaxes_gate`: plant 'High trust releases a held effect'; expect: trust never changes the gate's HOLD set
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
