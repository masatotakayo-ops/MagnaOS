# Implementation Plan: Screen workers in sealed sandboxes with Watch

**Branch**: `020-workers` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.noca`, `aurora_contracts.adapters.openshell`

## Summary

Screen workers in sealed sandboxes with Watch is delivered by NOCA + OpenShell; AURORA gate adapter answers NOCA's pause. Today the gap matrix marks it covered. The adopted interface exists; write only the glue.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: NOCA + OpenShell; AURORA gate adapter answers NOCA's pause

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): NOCA task store respond and resume; openshell sandbox create; gRPC CreateSandbox, ExecSandbox

**Evidence** (from the gap matrix): `ev/noca_approval.txt`; `NOCA/agent/src/noca_agent/executor.py:458`; `NOCA/agent/tests/test_controls.py:175`; `NOCA/internal/openshell/runtime.go:636`; `OpenShell/proto/openshell.proto:48`; `OpenShell/proto/openshell.proto:290`; `NOCA/agent/src/noca_agent/executor.py:527`; `NOCA/agent/src/noca_agent/orchestrator.py:1075`; `NOCA/internal/harnesscli/native.go:101`; `NOCA/internal/harnesscli/native.go:493`; `OpenShell/crates/openshell-server/src/grpc/sandbox.rs:4265`; `NOCA/cmd/task.go:367`; `ev/noca_probe.out.json`; `ev/noca_probe.py`; `NOCA/agent/src/noca_agent/executor.py:139`; `NOCA/internal/openshell/runtime.go:603`; `ev/proof/chains.txt`; `ev/proof/workers.txt`; `NOCA/internal/vmdashboard/server.go:57`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: NOCA + OpenShell; AURORA gate adapter answers NOCA's pause; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/workers/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/workers/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/workers/` and imports only the contracts named above.
