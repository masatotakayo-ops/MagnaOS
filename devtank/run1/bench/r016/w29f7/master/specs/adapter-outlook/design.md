# Implementation Plan: Outlook and Entra adapter

**Kind**: adapter | **Date**: 2026-12-26 | **Status**: not built | **Features**: inbox, calendar, identity

**Architecture**: "Outlook, Gmail, Teams"

## Summary

Outlook mail and calendar through Microsoft Graph.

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

### To build (proposed, not written yet)

- list_mail (read)
- send_mail (send, held)
- list_events (read)
- write_event (outside_write, held)

## Data

OAuth tokens; delta links.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Delta link expired | full resync |
| 2 | Send refused by policy | show reason |
| 3 | Token revoked | mark broken |
| 4 | Air-gapped | paused |

## Cost

- Build: about 600 lines of new production code (estimate by judgment, not measured)
- Run: Cloud only: not run here
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Delta link expired | full resync | to write or confirm |
| 2 | Inject: Send refused by policy | show reason | to write or confirm |
| 3 | Inject: Token revoked | mark broken | to write or confirm |
| 4 | Inject: Air-gapped | paused | to write or confirm |

## Stand-in

to write

## Project Structure

- `aurora/services/adapter-outlook/` (to create)

## Complexity Tracking

No constitution violation to justify.
