# Implementation Plan: NeMo Guardrails adapter

**Kind**: adapter | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: safety

**Architecture**: "NeMo Guardrails (shipped with NOCA) screens inputs"

## Summary

Screen input text before it reaches an agent.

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

- Operable by asking: each proposed interface needs an Ask phrase before release (to write).
- Adopt first: only the listed operations of the adopted part are called.
- One safety gate: effects pass the gate before the component sees them.
- Test first: the rows marked to write or confirm are written before the code.

## Interfaces

### Built (functions and classes in the master)

- `aurora_contracts/adapters/nemo.py:4` `screen`(text, rail)

### To build (proposed, not written yet)

- screen(text, rail) -> only True passes

## Data

Rail configuration.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Rail raises | blocks |
| 2 | Anything but True | blocks |
| 3 | Model for the rail missing | blocks and tells the admin |
| 4 | Slow screening | timeout counts as block |

## Cost

- Build: about 40 lines of new production code (estimate by judgment, not measured)
- Run: Needs a model for most rails: not run here
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_adapters.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Rail raises | blocks | to write or confirm |
| 2 | Inject: Anything but True | blocks | to write or confirm |
| 3 | Inject: Model for the rail missing | blocks and tells the admin | to write or confirm |
| 4 | Inject: Slow screening | timeout counts as block | to write or confirm |

## Stand-in

a rail callable in tests

## Project Structure

- `aurora_contracts/adapters/nemo.py`

## Complexity Tracking

No constitution violation to justify.
