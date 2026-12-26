# Implementation Plan: Evolve: notice repeats, improve under locked tests, admin approval

**Branch**: `024-evolve` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Summary

Evolve is delivered by AgentVerse skill proposals + AURORA Evolve service. Today the gap matrix marks it partial. Missing: repeat detection, locked tests, admin approval by role.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse skill proposals + AURORA Evolve service

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): POST `/agents/api/skills/{name}/accept`. Checked: POST `/agents/api/skills/{name}/accept` (public, behind proxy) `AgentVerse-OS/agents/src/main.rs:126`; GET `/agents/api/runs` (public, behind proxy) `AgentVerse-OS/agents/src/main.rs:134`

**Evidence** (from the gap matrix): `AgentVerse-OS/agents/src/main.rs:126`; `AgentVerse-OS/agents/src/skills.rs:165`; `AgentVerse-OS/agents/src/main.rs:134`

**Search record**: `bench/reuse/evolve.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse skill proposals + AURORA Evolve service; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/evolve/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/evolve/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/evolve/` and imports only the contracts named above.
