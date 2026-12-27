# Implementation Plan: Budgets per job, agent, and desktop with warnings

**Branch**: `026-budgets` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.settings`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Summary

Budgets per job, agent, and desktop with warnings is delivered by AgentVerse budgets + AURORA Budget service. Today the gap matrix marks it partial. Missing: per job, per agent, per desktop.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse budgets + AURORA Budget service

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): GET and PUT `/api/agents/budgets`, state. Checked: GET,PUT `/api/agents/budgets` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:239`; POST `/api/usage/record` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:200`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:239`; `AgentVerse-OS/cloudd/src/api.rs:240`; `AgentVerse-OS/cloudd/src/budgets.rs:69`; `AgentVerse-OS/cloudd/src/api.rs:200`

**Search record**: `bench/reuse/budgets.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse budgets + AURORA Budget service; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/budgets/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/budgets/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/budgets/` and imports only the contracts named above.
