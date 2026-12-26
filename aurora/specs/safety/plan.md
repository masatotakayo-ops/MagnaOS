# Implementation Plan: Five-question safety gate on every effect

**Branch**: `028-safety` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.hover`, `aurora_contracts.adapters.noca`, `aurora_contracts.adapters.openshell`, `aurora_contracts.adapters.freefall`, `aurora_contracts.adapters.nemo`

## Summary

Five-question safety gate on every effect is delivered by Freefall SafetyGate + AURORA safety gate. Today the gap matrix marks it partial. Missing: one gate on every effect.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: Freefall SafetyGate + AURORA safety gate

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server, plus the member's own device (macOS and phone parts not run here)

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): SafetyGate.check; NOCA approval_required; AgentVerse session permission; Hover questions ported to a local model. Checked: OpenShell EvaluateHttpRequest middleware (public) `OpenShell/proto/supervisor_middleware.proto:42`; POST session permission (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:172`; Freefall confirm.request (public) `freefall/protocol/freefall-protocol.v1.json:108`

**Evidence** (from the gap matrix): `ev/pytest.txt`; `freefall/src/freefall/safety/gate.py:2358`; `freefall/src/freefall/safety/gate.py:2903`; `AgentVerse-OS/cloudd/src/api.rs:172`; `hover/src-rust/src/decision.rs:61`; `OpenShell/proto/supervisor_middleware.proto:42`; `freefall/protocol/freefall-protocol.v1.json:108`

**Search record**: `bench/reuse/safety.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: Freefall SafetyGate + AURORA safety gate; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/safety/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/safety/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/safety/` and imports only the contracts named above.
