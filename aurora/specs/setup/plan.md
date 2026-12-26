# Implementation Plan: First-run wizard, company and just me paths

**Branch**: `032-setup` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.settings`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.keycloak`

## Summary

First-run wizard, company and just me paths is delivered by AgentVerse wizard + AURORA wizard. Today the gap matrix marks it partial. Missing: company and just-me paths.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse wizard + AURORA wizard

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): `/api/setup`, tailscale login, edge-host, done. Checked: GET `/api/setup` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:283`; PUT `/api/setup/done` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:286`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:283`; `AgentVerse-OS/cloudd/src/api.rs:284`; `AgentVerse-OS/cloudd/src/api.rs:286`

**Search record**: `bench/reuse/setup.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse wizard + AURORA wizard; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/setup/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/setup/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/setup/` and imports only the contracts named above.
