# Implementation Plan: Artifacts: documents, sheets, decks, apps, code, media with versions

**Branch**: `004-artifacts` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.buzz`

## Summary

Artifacts is delivered by AURORA Artifacts service + adopted editors. Today the gap matrix marks it missing. No versioned artifact model.

**Reuse-first candidate**: `ether/etherpad`, licence Apache-2.0. Adopted in part: versioned text documents only, no sheets, decks, or media.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA Artifacts service + adopted editors

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): PUT project file; Store install for editors. Checked: Buzz kind 45010 artifact (public) `buzz/crates/buzz-core/src/kind.rs:697`; GET `/api/files/{root}/read` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:275`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:186`; `AgentVerse-OS/cloudd/src/api.rs:242`; `buzz/crates/buzz-core/src/kind.rs:697`; `AgentVerse-OS/cloudd/src/api.rs:275`; `ev/reuse/artifacts.json`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AURORA Artifacts service + adopted editors, pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/artifacts/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/artifacts/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/artifacts/` and imports only the contracts named above.
