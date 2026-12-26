# Implementation Plan: LiveKit adapter

**Kind**: adapter | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: meetings, voice

**Architecture**: "Meetings: LiveKit"

## Summary

Meetings and visible agent participants.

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
| start_meeting | write | Start a meeting now | name | none |
| who_is_there | read | Who is in the meeting | room | none |
| remove | access | Remove them from the meeting | room, identity | none |
| send_note | send | Send this to the meeting | room, data | none |
| set_permission | access | Let them speak | room, identity, permission | none |
| end_meeting | delete | End the meeting | room | none |

### Built (functions and classes in the master)

- `aurora_contracts/adapters/livekit.py:5` `LiveKit` methods: validate, build
- `aurora_contracts/adapters/livekit_agents.py:6` `check_packages`(names)

## Data

Room to desktop and class.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Hidden participant requested | refused |
| 2 | Server down | meetings fail with the reason |
| 3 | Recording without consent | egress starts only after the notice |
| 4 | Local inference package present | check_packages refuses it |

## Cost

- Build: about 200 lines of new production code (estimate by judgment, not measured)
- Run: Image livekit/livekit-server:v1.14.1, 153 MB (measured)
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_adapters.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Hidden participant requested | refused | to write or confirm |
| 2 | Inject: Server down | meetings fail with the reason | to write or confirm |
| 3 | Inject: Recording without consent | egress starts only after the notice | to write or confirm |
| 4 | Inject: Local inference package present | check_packages refuses it | to write or confirm |

## Stand-in

none in the slice

## Project Structure

- `aurora_contracts/adapters/livekit.py`
- `aurora_contracts/adapters/livekit_agents.py`

## Complexity Tracking

No constitution violation to justify.
