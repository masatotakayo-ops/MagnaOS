# Implementation Plan: Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows

**Branch**: `046-desktops` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Summary

Desktops (Plant, Finance, Personal) with their own apps, agents, groups, windows is delivered by AURORA desktops service over AgentVerse projects. Today the gap matrix marks it missing. No grouping of projects, apps, agents, and windows.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA desktops service over AgentVerse projects

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): `/api/projects`, `/api/agents/layout`. Checked: GET,PUT `/api/agents/layout` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:238`; GET,POST `/api/projects` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:133`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:133`; `AgentVerse-OS/cloudd/src/api.rs:238`; `bench/reuse/desktops.json`

## Reuse-first decision

- **Candidate**: `Minidoracat/mcp-feedback-enhanced`
- **Licence**: MIT, read in `bench/reuse/repos/Minidoracat__mcp-feedback-enhanced/LICENSE`
- **Decision**: Rejected.
- **Reason** (from the gap matrix, not run here): no: unrelated search hit (feedback MCP server).
- **Search record**: `bench/reuse/desktops.json`
- **Permissive results not read**: 5: `LikhithSP/MacOS-Web-Simulator`, `zoom/skills`, `cevheri/flutter-bloc-advanced`, `shamisen-dev/gemini-mcp-hub`, `LovesWorking/react-query-external-sync`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AURORA desktops service over AgentVerse projects; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/desktops/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/desktops/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/desktops/` and imports only the contracts named above.
