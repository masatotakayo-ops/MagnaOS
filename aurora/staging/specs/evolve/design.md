# Implementation Plan: Evolve

**Branch**: `evolve` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Notices repeated work, proposes routines, and keeps a changed prompt only if it beats the current one.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: Ledger, AgentVerse routines, held-out test sets

**Storage**: candidates and scores in the workspace database; locked scores are read only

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
- to build `services/evolve.py:find_repeats(ledger, threshold=5)`
- to build `services/evolve.py:compare(current, candidate, heldout)`
- to build `services/evolve.py:offer(candidate)`

## Data

- Candidate: pattern, job ids, proposed routine, scores on held-out, replay, and safety sets, admin decision

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A candidate edits its own score set | sets are outside its write area | to build: event `evolve.score_write_refused`; seen by: admin | `todo test_scores_locked` |
| A change wins on tests and fails safety | any safety drop rejects | to build: event `evolve.rejected`; seen by: admin | `todo test_safety_veto` |
| An update ships unapproved | admin approval is required in version 1 | to build: event `decision.needed`; seen by: admin | `todo test_admin_approves` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/job.py` 169 lines.
- To build: about 700 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): none yet.
2. To write first, each failing before its code exists:
   - `todo test_scores_locked`: plant 'A candidate edits its own score set'; expect: sets are outside its write area
   - `todo test_safety_veto`: plant 'A change wins on tests and fails safety'; expect: any safety drop rejects
   - `todo test_admin_approves`: plant 'An update ships unapproved'; expect: admin approval is required in version 1
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
