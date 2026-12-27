# Implementation Plan: Decide: one approval queue with evidence and undo

**Branch**: `003-decide` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.noca`, `aurora_contracts.adapters.openshell`

## Summary

Decide is delivered by AgentVerse Inbox + NOCA and OpenShell approvals + AURORA Decide service. Today the gap matrix marks it partial. Missing: one queue across AgentVerse, NOCA, and OpenShell, evidence, and undo.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse Inbox + NOCA and OpenShell approvals + AURORA Decide service

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): GET `/agents/api/inbox`; POST session permission; NOCA respond; OpenShell ApproveDraftChunk. Checked: POST session permission (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:172`; OpenShell ApproveDraftChunk (public) `OpenShell/proto/openshell.proto:818`; NOCA task respond approve or deny (public) `NOCA/cmd/task.go:185`; Buzz kind 46030 approval grant (public) `buzz/crates/buzz-core/src/kind.rs:709`

**Evidence** (from the gap matrix): `AgentVerse-OS/agents/src/main.rs:114`; `AgentVerse-OS/agents/src/api.rs:71`; `AgentVerse-OS/cloudd/src/api.rs:172`; `OpenShell/proto/openshell.proto:818`; `NOCA/agent/src/noca_agent/executor.py:139`; `NOCA/cmd/task.go:185`; `buzz/crates/buzz-core/src/kind.rs:709`

**Search record**: `bench/reuse/decide.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse Inbox + NOCA and OpenShell approvals + AURORA Decide service; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/decide/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/decide/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/decide/` and imports only the contracts named above.
