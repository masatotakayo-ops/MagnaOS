# Implementation Plan: Teach by showing

**Kind**: service | **Date**: 2026-12-26 | **Status**: not built | **Features**: teach, flows

**Architecture**: "Teach by showing records"

## Summary

Record a task once, check it, then run it as a routine.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: freefall, noca, autonomy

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

- record.start, record.step, record.stop from the desktop agent
- POST /routines {from recording}
- POST /routines/{id}/replay-check in a sealed sandbox
- schedule: AgentVerse routines API

## Data

Recording (buttons pressed and what was on screen, never password fields), routine steps, replay result.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Screen differs at replay | routine stays unapproved and names the step |
| 2 | Recording holds a secret | password fields are not read; redact before storing |
| 3 | Replay has a real effect | sandbox with no live accounts |
| 4 | Scheduled run while offline | skipped and reported |

## Cost

- Build: about 1200 lines of new production code (estimate by judgment, not measured)
- Run: A NOCA sandbox per replay (not run here)
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Screen differs at replay | routine stays unapproved and names the step | to write or confirm |
| 2 | Inject: Recording holds a secret | password fields are not read; redact before storing | to write or confirm |
| 3 | Inject: Replay has a real effect | sandbox with no live accounts | to write or confirm |
| 4 | Inject: Scheduled run while offline | skipped and reported | to write or confirm |


## Project Structure

- `aurora/services/teach/` (to create)

## Complexity Tracking

No constitution violation to justify.
