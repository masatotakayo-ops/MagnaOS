# Implementation Plan: Groups: chat, threads, forums, canvases

**Branch**: `007-groups` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.buzz`

## Summary

Groups is delivered by Buzz channels + AURORA groups service. Today the gap matrix marks it partial. Missing: AURORA groups service and client screen.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: Buzz channels + AURORA groups service

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Relay events: create group 9007, put user 9000, remove user 9001; members 39002, roles 39003; AURORA service calls `buzz/crates/buzz-core/src/kind.rs:426`. Checked: Buzz kind 9007 create group (public) `buzz/crates/buzz-core/src/kind.rs:434`

**Evidence** (from the gap matrix): `ev/buzz_schema_output.txt`; `buzz/crates/buzz-core/src/kind.rs:426`; `buzz/crates/buzz-core/src/kind.rs:428`; `buzz/crates/buzz-relay/src/handlers/side_effects.rs:2084`; `buzz/crates/buzz-relay/src/handlers/side_effects.rs:2460`; `buzz/crates/buzz-relay/src/handlers/side_effects.rs:3253`; `buzz/crates/buzz-core/src/channel.rs:415`; `buzz/crates/buzz-relay/src/handlers/groups.rs:331`; `buzz/migrations/0121_group_channel_type.sql:4`; `buzz/crates/buzz-relay/src/handlers/side_effects.rs:2984`; `buzz/crates/buzz-relay/src/handlers/ingest.rs:3696`; `buzz/crates/buzz-relay/src/handlers/side_effects.rs:2260`; `buzz/crates/buzz-relay/src/handlers/ingest.rs:4545`; `buzz/crates/buzz-core/src/channel.rs:598`; `buzz/crates/buzz-relay/src/handlers/ingest.rs:4745`; `buzz/crates/buzz-relay/src/handlers/ingest.rs:3232`; `buzz/crates/buzz-relay/src/handlers/ingest.rs:3839`; `buzz/crates/buzz-relay/src/handlers/side_effects.rs:2857`; `ev/buzz_map.txt`; `ev/slot_interfaces.txt`; `buzz/crates/buzz-core/src/kind.rs:434`; `ev/buzz_bridge_result.txt`

**Search record**: `bench/reuse/groups.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: Buzz channels + AURORA groups service; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/groups/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/groups/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/groups/` and imports only the contracts named above.
