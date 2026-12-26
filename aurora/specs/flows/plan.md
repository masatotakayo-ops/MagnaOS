# Implementation Plan: Workflows and routines by schedule, webhook, or event

**Branch**: `023-flows` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Summary

Workflows and routines by schedule, webhook, or event is delivered by AgentVerse routines. Today the gap matrix marks it covered. The adopted interface exists; write only the glue.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse routines

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): GET and POST `/agents/api/routines`, run, token; `/agents/api/hooks/{token}`

**Evidence** (from the gap matrix): `AgentVerse-OS/agents/src/main.rs:128`; `AgentVerse-OS/agents/src/main.rs:130`; `AgentVerse-OS/agents/src/main.rs:136`; `AgentVerse-OS/agents/src/routines.rs:3`; `AgentVerse-OS/agents/src/routines.rs:1231`; `AgentVerse-OS/agents/src/routines.rs:1256`; `AgentVerse-OS/agents/src/routines.rs:568`; `AgentVerse-OS/agents/src/routines.rs:1051`; `ev/proof/chains.txt`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse routines; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/flows/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/flows/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/flows/` and imports only the contracts named above.
