# Implementation Plan: Zoom adapter

**Kind**: adapter | **Date**: 2026-12-26 | **Status**: not built | **Features**: integrations, meetings

**Architecture**: "Meetings, recordings, transcripts, and Team Chat"

## Summary

Zoom through its official interfaces.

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

- list_meetings (read)
- get_recording (read)
- get_transcript (read)
- chat_post (send, held)
- join_as_notetaker (write)

## Data

OAuth tokens; cursors.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Token expired | refresh once, then mark broken |
| 2 | Meeting SDK needs approval | record it as blocked |
| 3 | Webhook forged | verify the signature |
| 4 | Air-gapped | paused |

## Cost

- Build: about 700 lines of new production code (estimate by judgment, not measured)
- Run: Cloud only: not run here
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Token expired | refresh once, then mark broken | to write or confirm |
| 2 | Inject: Meeting SDK needs approval | record it as blocked | to write or confirm |
| 3 | Inject: Webhook forged | verify the signature | to write or confirm |
| 4 | Inject: Air-gapped | paused | to write or confirm |

## Stand-in

to write

## Project Structure

- `aurora/services/adapter-zoom/` (to create)

## Complexity Tracking

No constitution violation to justify.
