# Implementation Plan: Projects as sealed containers with project tools

**Branch**: `011-projects` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Summary

Projects as sealed containers with project tools is delivered by AgentVerse cloudd + Incus. Today the gap matrix marks it covered. The adopted interface exists; write only the glue.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse cloudd + Incus

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Project and workspace routes

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:135`; `AgentVerse-OS/templates/incus/main.tf:324`; `AgentVerse-OS/cloudd/src/api.rs:397`; `AgentVerse-OS/cloudd/src/service.rs:529`; `ev/proof/chains.txt`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse cloudd + Incus; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/projects/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/projects/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/projects/` and imports only the contracts named above.
