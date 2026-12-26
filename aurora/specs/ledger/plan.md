# Implementation Plan: Work Ledger and spend ledger

**Branch**: `025-ledger` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Summary

Work Ledger and spend ledger is delivered by AgentVerse usage ledger + AURORA Work Ledger. Today the gap matrix marks it partial. Missing: the job-step ledger.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse usage ledger + AURORA Work Ledger

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): POST `/api/usage/record`; GET `/api/usage/export.csv`. Checked: GET `/api/usage/export.csv` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:203`; GET session events (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:164`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:200`; `AgentVerse-OS/cloudd/src/api.rs:203`; `buzz/crates/buzz-audit/src/action.rs:8`; `AgentVerse-OS/cloudd/src/api.rs:164`

**Search record**: `bench/reuse/ledger.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse usage ledger + AURORA Work Ledger; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/ledger/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/ledger/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/ledger/` and imports only the contracts named above.
