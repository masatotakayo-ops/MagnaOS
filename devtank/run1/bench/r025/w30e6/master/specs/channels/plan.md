# Implementation Plan: Notification channels

**Branch**: `041-channels` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.events`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Summary

Notification channels is delivered by AgentVerse channels + AURORA notification service. Today the gap matrix marks it partial. Missing: a run here.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse channels + AURORA notification service

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): GET and POST `/agents/api/notify/channels`, test; AURORA service calls `AgentVerse-OS/agents/src/main.rs:166`. Checked:

**Evidence** (from the gap matrix): `AgentVerse-OS/agents/src/main.rs:166`; `AgentVerse-OS/agents/src/main.rs:168`; `ev/slot_interfaces.txt`

**Search record**: `bench/reuse/channels.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse channels + AURORA notification service; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/channels/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/channels/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/channels/` and imports only the contracts named above.
