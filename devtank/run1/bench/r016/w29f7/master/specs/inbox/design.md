# Implementation Plan: Inbox and Calendar

**Kind**: service | **Date**: 2026-12-26 | **Status**: not built | **Features**: inbox, calendar, channels

**Architecture**: "Inbox and Calendar"

## Summary

One list of messages and one calendar.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: outlook, gmail, teams, zoom, webex, decide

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

- GET /inbox?bucket=
- POST /inbox/{id}/reply (held)
- GET /calendar/find-time
- sync jobs per connector

## Data

Message index with source, bucket, and a pointer to the original; calendar events mirrored both directions with a sync token.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Provider rate limit | back off and keep the cursor |
| 2 | Same event edited on both sides | newer edit wins and the loser is kept in history |
| 3 | Token revoked | connector marked broken; admin told |
| 4 | Email text gives instructions | third gate question; sends stay held |

## Cost

- Build: about 1800 lines of new production code (estimate by judgment, not measured)
- Run: Small service; storage grows with mail
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Provider rate limit | back off and keep the cursor | to write or confirm |
| 2 | Inject: Same event edited on both sides | newer edit wins and the loser is kept in history | to write or confirm |
| 3 | Inject: Token revoked | connector marked broken; admin told | to write or confirm |
| 4 | Inject: Email text gives instructions | third gate question; sends stay held | to write or confirm |


## Project Structure

- `aurora/services/inbox/` (to create)

## Complexity Tracking

No constitution violation to justify.
