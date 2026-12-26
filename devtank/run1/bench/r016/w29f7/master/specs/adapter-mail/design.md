# Implementation Plan: Mail adapter

**Kind**: adapter | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: inbox

**Architecture**: "the Mail and Orders task"

## Summary

Send the approved bytes as mail.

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
| send | send | Send this mail | to, body | none |

### Built (functions and classes in the master)

- `aurora_slice/mail.py:4` `Mail` methods: build

## Data

None.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Server refuses | job fails; nothing marked sent |
| 2 | Timeout after send | read the sent folder before any resend |
| 3 | Body differs from approved | digest mismatch blocks |
| 4 | Bad recipient | refused by validate, to be written |

## Cost

- Build: about 200 lines of new production code (estimate by judgment, not measured)
- Run: Small
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_designs.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Server refuses | job fails; nothing marked sent | to write or confirm |
| 2 | Inject: Timeout after send | read the sent folder before any resend | to write or confirm |
| 3 | Inject: Body differs from approved | digest mismatch blocks | to write or confirm |
| 4 | Inject: Bad recipient | refused by validate, to be written | to write or confirm |

## Stand-in

mock transport

## Project Structure

- `aurora_slice/mail.py`

## Complexity Tracking

No constitution violation to justify.
