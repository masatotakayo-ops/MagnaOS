# Implementation Plan: Updates, backups, and network

**Kind**: service | **Date**: 2026-12-26 | **Status**: not built | **Features**: updates, backups, network

**Architecture**: "ZFS snapshots and a restic repository"

## Summary

Use AgentVerse's updates and backups for the AURORA services too.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: agentverse, wizard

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

- POST /updates/check and apply (AgentVerse update path)
- POST /backups/run, /restore (restic)
- Tailscale or Headscale setup in the wizard

## Data

Package versions and signatures, snapshot list, restic repository on the server.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | New version does not come up | automatic rollback |
| 2 | Backup never restored | scheduled restore test |
| 3 | Restic password lost | shown once at setup; stated as unrecoverable |
| 4 | Headscale unproven | listed as candidate; verify before the air-gapped release |

## Cost

- Build: about 500 lines of new production code (estimate by judgment, not measured)
- Run: Disk for snapshots; not measured
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: New version does not come up | automatic rollback | to write or confirm |
| 2 | Inject: Backup never restored | scheduled restore test | to write or confirm |
| 3 | Inject: Restic password lost | shown once at setup; stated as unrecoverable | to write or confirm |
| 4 | Inject: Headscale unproven | listed as candidate; verify before the air-gapped release | to write or confirm |


## Project Structure

- `aurora/services/operations/` (to create)

## Complexity Tracking

No constitution violation to justify.
