# Implementation Plan: Search

**Kind**: service | **Date**: 2026-12-26 | **Status**: not built | **Features**: search

**Architecture**: "One index for messages"

## Summary

One search that returns only what the asker may see.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: artifacts, groups, compliance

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

- GET /search?q= (results filtered by the asker's clearance)
- index feed from Ledger, Buzz, and artifacts

## Data

Postgres full text index with class and desktop on every row; Buzz search for messages.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Result leaks above clearance | filter in the query, not after |
| 2 | Index lags | show the age of the index |
| 3 | Deleted item still found | tombstones applied before serving |
| 4 | Legal hold item purged | retention job skips held items |

## Cost

- Build: about 500 lines of new production code (estimate by judgment, not measured)
- Run: Index size not measured
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Result leaks above clearance | filter in the query, not after | to write or confirm |
| 2 | Inject: Index lags | show the age of the index | to write or confirm |
| 3 | Inject: Deleted item still found | tombstones applied before serving | to write or confirm |
| 4 | Inject: Legal hold item purged | retention job skips held items | to write or confirm |


## Project Structure

- `aurora/services/search/` (to create)

## Complexity Tracking

No constitution violation to justify.
