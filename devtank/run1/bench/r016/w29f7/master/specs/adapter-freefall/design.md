# Implementation Plan: Freefall adapter

**Kind**: adapter | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: deskagent

**Architecture**: "How Freefall is wrapped"

## Summary

One visible desktop step per gate decision.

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
| observe | read | What is on my screen | none | none |
| tasks | read | What is the desktop agent doing | none | none |
| act | outside_write | Do this step on my screen | lines | none |
| stop | write | Stop on my screen | none | none |

### Built (functions and classes in the master)

- `aurora_contracts/adapters/freefall.py:9` `Freefall` methods: validate, build

## Data

None.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Goal-level tools would hide steps | run_task and set_mode are deliberately absent |
| 2 | MCP server not running | job says the device is unreachable |
| 3 | User moves the mouse | Freefall pauses; job held |
| 4 | Password field in view | never read |

## Cost

- Build: about 100 lines of new production code (estimate by judgment, not measured)
- Run: Runs on the user's machine
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Goal-level tools would hide steps | run_task and set_mode are deliberately absent | to write or confirm |
| 2 | Inject: MCP server not running | job says the device is unreachable | to write or confirm |
| 3 | Inject: User moves the mouse | Freefall pauses; job held | to write or confirm |
| 4 | Inject: Password field in view | never read | to write or confirm |

## Stand-in

none in the slice

## Project Structure

- `aurora_contracts/adapters/freefall.py`

## Complexity Tracking

No constitution violation to justify.
