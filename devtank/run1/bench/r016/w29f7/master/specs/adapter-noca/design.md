# Implementation Plan: NOCA adapter

**Kind**: adapter | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: workers, wall

**Architecture**: "How NOCA is wrapped"

## Summary

Drive screen workers by NOCA's own command line.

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
| run | outside_write | Have a worker do this | task_id, query, mode | none |
| status | read | How is that worker doing | task_id | none |
| events | read | Show the worker steps | task_id, after | none |
| pause | write | Pause the worker | task_id | none |
| stop | write | Stop the worker | task_id | none |
| respond | outside_write | Approve the worker step | task_id, request_id, decision | none |
| answer | outside_write | Answer the worker question | task_id, request_id, answer | none |
| resume | outside_write | Let the worker continue | task_id | none |

### Built (functions and classes in the master)

- `aurora_contracts/adapters/noca.py:8` `Noca` methods: validate, build
- `aurora_contracts/adapters/noca.py:43` `NocaBridge` methods: pull, decide, resume

## Data

Task id to job id map.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Pause happens before tool calls, not effects | worker drafts; AURORA sends the approved bytes |
| 2 | Command line exits non-zero | job fails with the message |
| 3 | Event file half written | read complete lines only |
| 4 | GPL archives at install | fetched at install, not bundled; legal review |

## Cost

- Build: about 250 lines of new production code (estimate by judgment, not measured)
- Run: Sealed desktops need KVM and a GPU: not run here
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_adapters.py`; `tests/test_drift.py`; `tests/test_slice_carried.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Pause happens before tool calls, not effects | worker drafts; AURORA sends the approved bytes | to write or confirm |
| 2 | Inject: Command line exits non-zero | job fails with the message | to write or confirm |
| 3 | Inject: Event file half written | read complete lines only | to write or confirm |
| 4 | Inject: GPL archives at install | fetched at install, not bundled; legal review | to write or confirm |

## Stand-in

MockNoca (aurora_slice/mocks.py) and the ticket worker

## Project Structure

- `aurora_contracts/adapters/noca.py`

## Complexity Tracking

No constitution violation to justify.
