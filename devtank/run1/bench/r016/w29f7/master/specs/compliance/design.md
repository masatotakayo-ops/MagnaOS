# Implementation Plan: Compliance

**Kind**: service | **Date**: 2026-12-26 | **Status**: not built | **Features**: compliance

**Architecture**: "Retention per type"

## Summary

Retention, holds, search, and export.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: ledger, search, artifacts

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

- PUT /retention/{type}
- POST /holds
- POST /ediscovery/export
- GET /audit/export

## Data

Retention rules, legal holds, export manifests with hashes.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Purge deletes held data | hold check inside the delete transaction |
| 2 | Export tampered in transit | signed manifest |
| 3 | Recording without consent | meeting cannot record until everyone is told |
| 4 | Audit log gap | Ledger verify fails and the export says so |

## Cost

- Build: about 800 lines of new production code (estimate by judgment, not measured)
- Run: Disk for exports
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Purge deletes held data | hold check inside the delete transaction | to write or confirm |
| 2 | Inject: Export tampered in transit | signed manifest | to write or confirm |
| 3 | Inject: Recording without consent | meeting cannot record until everyone is told | to write or confirm |
| 4 | Inject: Audit log gap | Ledger verify fails and the export says so | to write or confirm |


## Project Structure

- `aurora/services/compliance/` (to create)

## Complexity Tracking

No constitution violation to justify.
