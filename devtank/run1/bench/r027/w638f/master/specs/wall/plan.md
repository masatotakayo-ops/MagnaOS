# Implementation Plan: Workforce wall of all workers

**Branch**: `021-wall` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.noca`

## Summary

Workforce wall of all workers is delivered by NOCA VM dashboard + AURORA wall service. Today the gap matrix marks it partial. Missing: the AURORA wall service that joins VM, sandbox, and task records.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: NOCA VM dashboard + AURORA wall service

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): GET `/api/vms`

**Evidence** (from the gap matrix): `NOCA/internal/vmdashboard/server.go:55`; `NOCA/internal/vmdashboard/server.go:197`; `ev/proof/chains.txt`; `NOCA/internal/vmdashboard/server.go:197`; `NOCA/internal/vmdashboard/server.go:258`; `NOCA/internal/vmdashboard/types.go:25`; `ev/r5/desk.txt`

**Search record**: `bench/reuse/wall.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: NOCA VM dashboard + AURORA wall service; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/wall/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/wall/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/wall/` and imports only the contracts named above.
