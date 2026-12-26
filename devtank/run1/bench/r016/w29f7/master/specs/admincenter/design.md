# Implementation Plan: Admin center

**Kind**: service | **Date**: 2026-12-26 | **Status**: not built | **Features**: admincenter, people, orgchart

**Architecture**: "Admin center"

## Summary

One console for people, roles, agents, and policy.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: keycloak, settings, ledger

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

- GET /admin/people, POST /admin/people (through Keycloak)
- PUT /admin/roles matrix
- PUT /admin/policies
- GET /admin/audit

## Data

No own user store: people and groups stay in Keycloak; role matrix and desktop policies in Postgres.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Last owner removed | refused |
| 2 | Keycloak down | read from the last sync, no writes |
| 3 | Delegated admin acts outside their desktop | denied by scope |
| 4 | Offboarded person keeps a live token | sign out call plus short token life |

## Cost

- Build: about 1500 lines of new production code (estimate by judgment, not measured)
- Run: Web pages served by the aurora process
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Last owner removed | refused | to write or confirm |
| 2 | Inject: Keycloak down | read from the last sync, no writes | to write or confirm |
| 3 | Inject: Delegated admin acts outside their desktop | denied by scope | to write or confirm |
| 4 | Inject: Offboarded person keeps a live token | sign out call plus short token life | to write or confirm |


## Project Structure

- `aurora/services/admincenter/` (to create)

## Complexity Tracking

No constitution violation to justify.
