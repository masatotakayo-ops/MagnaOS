# Implementation Plan: Compliance: retention, legal holds, eDiscovery, consent, audit export

**Branch**: `035-compliance` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.buzz`

## Summary

Compliance is delivered by Buzz audit + AURORA compliance service. Today the gap matrix marks it partial. Missing: retention, legal holds, eDiscovery, consent, export.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: Buzz audit + AURORA compliance service

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Buzz `/query` for export; `/api/usage/export.csv`. Checked: Buzz GET `/moderation/audit` (public) `buzz/crates/buzz-relay/src/router.rs:625`

**Evidence** (from the gap matrix): `buzz/crates/buzz-relay/src/router.rs:519`; `AgentVerse-OS/cloudd/src/api.rs:203`; `buzz/crates/buzz-audit/src/lib.rs:3`; `buzz/crates/buzz-relay/src/router.rs:625`

**Search record**: `bench/reuse/compliance.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: Buzz audit + AURORA compliance service; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/compliance/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/compliance/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/compliance/` and imports only the contracts named above.
