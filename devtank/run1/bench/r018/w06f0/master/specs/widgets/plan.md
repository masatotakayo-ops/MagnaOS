# Implementation Plan: Desktop widgets

**Branch**: `048-widgets` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.events`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Summary

Desktop widgets is delivered by AgentVerse widget feed + AURORA widgets interface. Today the gap matrix marks it partial. Missing: a run here and the AURORA look.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse widget feed + AURORA widgets interface

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): GET `/api/widgets/feed`; AURORA service calls `AgentVerse-OS/cloudd/src/api.rs:270`. Checked: Svelte widget registry, no plugin interface (internal) `AgentVerse-OS/desktop/src/lib/widgets.svelte.ts:7`; GET `/api/widgets/feed` (data only) (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:270`

**Evidence** (from the gap matrix): `AgentVerse-OS/desktop/src/lib/widgets.svelte.ts:7`; `AgentVerse-OS/cloudd/src/api.rs:270`; `ev/slot_interfaces.txt`

**Search record**: `bench/reuse/widgets.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse widget feed + AURORA widgets interface; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/widgets/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/widgets/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/widgets/` and imports only the contracts named above.
