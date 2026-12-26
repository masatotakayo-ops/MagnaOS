# Implementation Plan: Passwords and Access

**Kind**: service | **Date**: 2026-12-26 | **Status**: not built | **Features**: passwords

**Architecture**: "Passwords and Access"

## Summary

Agents use keys they never see.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: gate, ledger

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

- POST /secrets (write only)
- the gate adds a secret to an outgoing request
- POST /secrets/{id}/revoke

## Data

Secrets encrypted with a server key; use log without values.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Secret echoed by a component error | redact outbound error text |
| 2 | Server key lost | secrets must be entered again; stated in backup docs |
| 3 | Agent asks to read a secret | no read call exists |
| 4 | Revoked secret still cached | cache none |

## Cost

- Build: about 400 lines of new production code (estimate by judgment, not measured)
- Run: Negligible
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Secret echoed by a component error | redact outbound error text | to write or confirm |
| 2 | Inject: Server key lost | secrets must be entered again; stated in backup docs | to write or confirm |
| 3 | Inject: Agent asks to read a secret | no read call exists | to write or confirm |
| 4 | Inject: Revoked secret still cached | cache none | to write or confirm |


## Project Structure

- `aurora/services/passwords/` (to create)

## Complexity Tracking

No constitution violation to justify.
