# Implementation Plan: Desk tools adapter

**Kind**: adapter | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: files, safety

**Architecture**: "All of them act only through the safety gate"

## Summary

The effects a worker's hands can ask for.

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
| write | write | Write this project file | path, text | none |
| write_outside | outside_write | Write outside the project | path, text | none |
| delete | delete | Delete this file | path | none |
| pay | pay | Pay this | to, amount | none |
| grant | access | Give this access | who, role | none |

### Built (functions and classes in the master)

- `aurora_slice/desk.py:7` `Desk` methods: inside, resolve, validate, build
- `aurora_slice/desk.py:34` `MockHands`
- `aurora_slice/hands.py:19` `jailed`(code)
- `aurora_slice/hands.py:25` `request`(s, task, line)
- `aurora_slice/hands.py:39` `run`(s, task, code, seconds, jail)

## Data

Files inside the job's project folder.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Path leaves the project | refused or held as outside_write |
| 2 | Jail unavailable | code does not run |
| 3 | Payment requested by a worker | held or refused |
| 4 | Huge output | capped |

## Cost

- Build: about 150 lines of new production code (estimate by judgment, not measured)
- Run: In process
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_designs.py`; `tests/test_hands.py`; `tests/test_r14.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Path leaves the project | refused or held as outside_write | to write or confirm |
| 2 | Inject: Jail unavailable | code does not run | to write or confirm |
| 3 | Inject: Payment requested by a worker | held or refused | to write or confirm |
| 4 | Inject: Huge output | capped | to write or confirm |

## Stand-in

MockHands

## Project Structure

- `aurora_slice/desk.py`
- `aurora_slice/hands.py`

## Complexity Tracking

No constitution violation to justify.
