# Implementation Plan: Hover guard adapter

**Kind**: adapter | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: safety

**Architecture**: "The questions come from Hover"

## Summary

Hover's check, only able to make the gate stricter.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: gate, ledger

**Storage**: see Data

**Testing**: pytest; smoke test against the staging stack

**Target Platform**: Linux server; Docker staging on the owner's Mac and in the cloud through G5

**Project Type**: adapter outside the adopted parts

**Constraints**: no fork of an adopted core; data stays on the server; every effect passes the gate

**Scale/Scope**: one workspace

## Constitution Check

- Operable by asking: each built operation lists how a person asks for it.
- Adopt first: only the listed operations of the adopted part are called.
- One safety gate: effects pass the gate before the component sees them.
- Test first: the rows marked to write or confirm are written before the code.

## Interfaces

### Built (closed operation list, read from the class)

| Operation | Effect | Asked as | Required | Optional |
|---|---|---|---|---|
| screen_step | read | Check this step | step | none |

### Built (functions and classes in the master)

- `aurora_contracts/adapters/hover.py:9` `Hover` methods: build, opinion

## Data

None.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Keyword rules miss 23 of 32 risky actions | never releases a hold |
| 2 | Judge errors | treated as hold |
| 3 | Long input | bounded before judging |
| 4 | Upstream rules change | pinned version; rerun the 32 cases |

## Cost

- Build: about 40 lines of new production code (estimate by judgment, not measured)
- Run: In process
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Keyword rules miss 23 of 32 risky actions | never releases a hold | to write or confirm |
| 2 | Inject: Judge errors | treated as hold | to write or confirm |
| 3 | Inject: Long input | bounded before judging | to write or confirm |
| 4 | Inject: Upstream rules change | pinned version; rerun the 32 cases | to write or confirm |

## Stand-in

none; code is lifted

## Project Structure

- `aurora_contracts/adapters/hover.py`

## Complexity Tracking

No constitution violation to justify.
