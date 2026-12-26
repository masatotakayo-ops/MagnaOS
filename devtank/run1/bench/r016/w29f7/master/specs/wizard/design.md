# Implementation Plan: First-run wizard

**Kind**: service | **Date**: 2026-12-26 | **Status**: not built | **Features**: setup

**Architecture**: "First-run wizard"

## Summary

Set up a workspace in 15 steps, or 14 for one person.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: settings, keycloak, desktops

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

- GET /setup/state
- PUT /setup/step/{n}
- POST /setup/finish -> writes through settings, emits setup.done

## Data

Draft answers per step; nothing is applied until finish.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Browser closed mid-setup | resume at the saved step |
| 2 | Server check fails | step stays open and names the fix |
| 3 | Finish half applied | each write is recorded; finish can be rerun safely |
| 4 | Someone else opens the wizard first | one-time setup token printed on the server console |

## Cost

- Build: about 900 lines of new production code (estimate by judgment, not measured)
- Run: One time
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Browser closed mid-setup | resume at the saved step | to write or confirm |
| 2 | Inject: Server check fails | step stays open and names the fix | to write or confirm |
| 3 | Inject: Finish half applied | each write is recorded; finish can be rerun safely | to write or confirm |
| 4 | Inject: Someone else opens the wizard first | one-time setup token printed on the server console | to write or confirm |


## Project Structure

- `aurora/services/wizard/` (to create)

## Complexity Tracking

No constitution violation to justify.
