# Implementation Plan: People: direct messages, profiles, presence

**Branch**: `005-people` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.buzz`

## Summary

People is delivered by Buzz + AURORA people service. Today the gap matrix marks it partial. Missing: AURORA people service (Keycloak sign-in to Buzz key, key custody, client screen).

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: Buzz + AURORA people service

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Signed events over relay `/events` and `/query`; kinds profile, DM open, presence; AURORA service calls `buzz/crates/buzz-relay/src/router.rs:518`. Checked: Buzz POST `/events` (signed) (public) `buzz/crates/buzz-relay/src/router.rs:518`; Buzz kind 9000 put user (public) `buzz/crates/buzz-core/src/kind.rs:426`

**Evidence** (from the gap matrix): `ev/buzz_schema_output.txt`; `buzz/crates/buzz-core/src/verification.rs:11`; `buzz/crates/buzz-relay/src/handlers/ingest.rs:3168`; `buzz/crates/buzz-auth/src/nip42.rs:56`; `buzz/crates/buzz-relay/src/router.rs:518`; `buzz/crates/buzz-admin/src/main.rs:256`; `buzz/crates/buzz-relay/src/handlers/command_executor.rs:573`; `buzz/crates/buzz-relay/src/handlers/command_executor.rs:614`; `buzz/crates/buzz-relay/src/handlers/side_effects.rs:404`; `buzz/crates/buzz-relay/src/handlers/event.rs:1506`; `buzz/crates/buzz-db/src/store/dm.rs:69`; `buzz/crates/buzz-relay/src/handlers/command_executor.rs:612`; `ev/buzz_map.txt`; `ev/slot_interfaces.txt`; `buzz/crates/buzz-core/src/kind.rs:426`; `ev/buzz_bridge_result.txt`

**Search record**: `bench/reuse/people.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: Buzz + AURORA people service; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/people/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/people/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/people/` and imports only the contracts named above.
