# Implementation Plan: Teach by showing: record, turn into routine, replay check

**Branch**: `022-teach` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.freefall`, `aurora_contracts.adapters.noca`

## Summary

Teach by showing is delivered by Freefall routines + NOCA replay + AURORA recorder. Today the gap matrix marks it partial. Missing: recording a person's own demonstration and a sealed replay check.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: Freefall routines + NOCA replay + AURORA recorder

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server, plus the member's own device (macOS and phone parts not run here)

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Freefall Recording class. Checked: Freefall routines.set (public) `freefall/protocol/freefall-protocol.v1.json:101`; NOCA task events (public) `NOCA/cmd/task.go:101`

**Evidence** (from the gap matrix): `ev/pytest.txt`; `freefall/src/freefall/tasks/routines.py:166`; `freefall/src/freefall/server/dispatch.py:773`; `freefall/protocol/freefall-protocol.v1.json:101`; `NOCA/cmd/task.go:101`

**Search record**: `bench/reuse/teach.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: Freefall routines + NOCA replay + AURORA recorder; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/teach/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/teach/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/teach/` and imports only the contracts named above.
