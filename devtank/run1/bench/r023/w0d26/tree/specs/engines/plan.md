# Implementation Plan: Six engines plus the company's own model

**Branch**: `015-engines` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Summary

Six engines plus the company's own model is delivered by AgentVerse agentd + AURORA engine. Today the gap matrix marks it partial. Missing: the company model as a seventh engine and the AURORA engine.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse agentd + AURORA engine

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Engine table; GET project engines. Checked: GET `/api/projects/{name}/engines` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:192`; GET `/api/llm/routes` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:196`

**Evidence** (from the gap matrix): `AgentVerse-OS/agentd/src/engines.rs:42`; `AgentVerse-OS/cloudd/src/api.rs:192`; `AgentVerse-OS/cloudd/src/api.rs:196`

**Search record**: `bench/reuse/engines.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse agentd + AURORA engine; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/engines/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/engines/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/engines/` and imports only the contracts named above.
