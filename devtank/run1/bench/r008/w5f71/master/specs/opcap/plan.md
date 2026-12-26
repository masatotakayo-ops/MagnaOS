# Implementation Plan: Operability layer: capability cards, coverage score, fully operable badge

**Branch**: `019-opcap` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.adapters.agentverse`

## Summary

Operability layer is delivered by AURORA operability service. Today the gap matrix marks it missing. Nothing maps or scores app functions.

**Reuse-first candidate**: `callstack/agent-device`, licence MIT. Adopted in part: drives apps on devices; no capability cards or score.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA operability service

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): GET `/api/openapi.json` (lists only 33 cloudd handlers); Store app list. Checked: GET `/api/openapi.json` (33 handlers only, E0005) (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:298`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:298`; `AgentVerse-OS/cloudd/src/api.rs:241`; `ev/reuse/opcap.json`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AURORA operability service, pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/opcap/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/opcap/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/opcap/` and imports only the contracts named above.
