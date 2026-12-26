# Implementation Plan: Evolve

**Kind**: service | **Date**: 2026-12-26 | **Status**: not built | **Features**: evolve

**Architecture**: "Evolve"

## Summary

Propose routines and better skills under locked scores.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: ledger, autonomy, models, decide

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

### To build (proposed, not written yet)

- POST /evolve/scan
- GET /evolve/offers
- POST /evolve/offers/{id}/accept (admin)
- rollback to the prior version

## Data

Repeated-job fingerprints, offers, locked held-out tests, version history of skills and prompts.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | New version scores better by luck | require held-out, replay, and safety graders together |
| 2 | Test set leaks into the prompt | test set readable only by the grader |
| 3 | Accepted change regresses in use | one step rollback |
| 4 | Offer built on private data | offer inherits the highest classification of its sources |

## Cost

- Build: about 1500 lines of new production code (estimate by judgment, not measured)
- Run: Runs off hours on the model server; model time not measured
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: New version scores better by luck | require held-out, replay, and safety graders together | to write or confirm |
| 2 | Inject: Test set leaks into the prompt | test set readable only by the grader | to write or confirm |
| 3 | Inject: Accepted change regresses in use | one step rollback | to write or confirm |
| 4 | Inject: Offer built on private data | offer inherits the highest classification of its sources | to write or confirm |


## Project Structure

- `aurora/services/evolve/` (to create)

## Complexity Tracking

No constitution violation to justify.
