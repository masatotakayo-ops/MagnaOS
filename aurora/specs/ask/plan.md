# Implementation Plan: Ask AURORA: one conversation that answers with evidence and acts

**Branch**: `001-ask` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Summary

Ask AURORA is delivered by AgentVerse + AURORA Ask service. Today the gap matrix marks it partial. Missing: one Ask conversation across the workspace with evidence and actions.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse + AURORA Ask service

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): POST session prompt; POST `/agents/api/chat`. Checked: POST session prompt (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:171`; POST `/agents/api/chats/{id}/messages` (public, behind proxy) `AgentVerse-OS/agents/src/main.rs:146`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:171`; `AgentVerse-OS/agents/src/main.rs:137`; `AgentVerse-OS/agents/src/main.rs:146`

**Search record**: `bench/reuse/ask.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse + AURORA Ask service; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/ask/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/ask/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/ask/` and imports only the contracts named above.
