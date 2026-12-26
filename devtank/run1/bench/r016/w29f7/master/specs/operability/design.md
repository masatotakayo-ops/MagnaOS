# Implementation Plan: Operability layer

**Kind**: service | **Date**: 2026-12-26 | **Status**: not built | **Features**: operability, opcap, store, mcp

**Architecture**: "Operability layer"

## Summary

Map, test, and score every app before AURORA operates it.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: noca, openshell, agentverse, gate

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

- POST /apps/{id}/map -> capability card
- GET /apps/{id}/card
- POST /apps/{id}/test -> coverage score
- MCP server: one tool per card action

## Data

Capability card per app and version (function, route, risk, undoable, test phrase, last result). Postgres JSON column.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | App update breaks a function | rerun the card tests on each version; drop the Fully operable mark |
| 2 | App has no API | screen worker fills the gap; score shows which part |
| 3 | Exploration clicks something destructive | sealed sandbox with no real data |
| 4 | Card claims 100 percent with untested functions | score counts only passed tests |

## Cost

- Build: about 2500 lines of new production code (estimate by judgment, not measured)
- Run: Needs a sandbox per mapping run; GPU and KVM not available here
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: App update breaks a function | rerun the card tests on each version; drop the Fully operable mark | to write or confirm |
| 2 | Inject: App has no API | screen worker fills the gap; score shows which part | to write or confirm |
| 3 | Inject: Exploration clicks something destructive | sealed sandbox with no real data | to write or confirm |
| 4 | Inject: Card claims 100 percent with untested functions | score counts only passed tests | to write or confirm |


## Project Structure

- `aurora/services/operability/` (to create)

## Complexity Tracking

No constitution violation to justify.
