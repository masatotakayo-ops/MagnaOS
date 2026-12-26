# Implementation Plan: Skyfall adapter

**Kind**: adapter | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: deskagent, airgap

**Architecture**: "Skyfall, the offline desktop agent"

## Summary

The offline Mac desktop agent through its 9 MCP tools.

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
| look | read | On my Mac: look | none | app, find |
| screenshot | read | On my Mac: screenshot | none | app |
| click | outside_write | On my Mac: click | id | none |
| type | outside_write | On my Mac: type | id, text | submit |
| press | outside_write | On my Mac: press | keys | none |
| scroll | outside_write | On my Mac: scroll | direction | id, amount |
| drag | outside_write | On my Mac: drag | id, lines | none |
| open | outside_write | On my Mac: open | none | app, url |
| stop | write | On my Mac: stop | none | none |

### Built (functions and classes in the master)

- `aurora_contracts/adapters/skyfall.py:7` `Skyfall` methods: validate, build

## Data

None.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | macOS older than 27 | does not start; say so and use Freefall |
| 2 | Model file fingerprint wrong | Skyfall refuses it |
| 3 | Permission dialog waits | job held until a real click |
| 4 | Nightly runtime changes | pin the version |

## Cost

- Build: about 80 lines of new production code (estimate by judgment, not measured)
- Run: Mac only: did not run on the owner's macOS 26.3
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: macOS older than 27 | does not start; say so and use Freefall | to write or confirm |
| 2 | Inject: Model file fingerprint wrong | Skyfall refuses it | to write or confirm |
| 3 | Inject: Permission dialog waits | job held until a real click | to write or confirm |
| 4 | Inject: Nightly runtime changes | pin the version | to write or confirm |

## Stand-in

none; source only

## Project Structure

- `aurora_contracts/adapters/skyfall.py`

## Complexity Tracking

No constitution violation to justify.
