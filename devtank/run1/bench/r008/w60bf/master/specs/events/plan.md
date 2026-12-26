# Implementation Plan: Event contract: sounds and visuals for every engine event

**Branch**: `050-events` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.events`, `aurora_contracts.settings`

## Summary

Event contract is delivered by AURORA interface. Today the gap matrix marks it missing. The desktop plays no sounds.

**Reuse-first candidate**: `mohak34/opencode-notifier`, licence MIT. Rejected: plugin for another tool.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA interface

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Subscribes to GET `/api/events`. Checked: no interface in any base source (grep new Audio\( or AudioContext)

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:372`; `ev/reuse/events.json`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AURORA interface, pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/events/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/events/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/events/` and imports only the contracts named above.
