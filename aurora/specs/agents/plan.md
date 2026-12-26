# Implementation Plan: Agents as members: chat, mention, categories

**Branch**: `006-agents` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.buzz`, `aurora_contracts.adapters.agentverse`

## Summary

Agents as members is delivered by Buzz + AgentVerse engines + AURORA bridge. Today the gap matrix marks it partial. Missing: bridge to agentd engines, categories.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: Buzz + AgentVerse engines + AURORA bridge

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Buzz role bot via kind 9000; GET and POST `/agents/api/agents`. Checked: Buzz kind 10100 agent profile (public) `buzz/crates/buzz-core/src/kind.rs:92`; GET,POST `/agents/api/agents` (public, behind proxy) `AgentVerse-OS/agents/src/main.rs:119`

**Evidence** (from the gap matrix): `ev/buzz_schema_output.txt`; `buzz/crates/buzz-cli/src/commands/agents.rs:945`; `buzz/crates/buzz-db/src/store/user.rs:319`; `buzz/crates/buzz-core/src/channel.rs:598`; `buzz/crates/buzz-cli/src/commands/channels.rs:1952`; `buzz/crates/buzz-sdk/src/builders.rs:869`; `buzz/crates/buzz-sdk/src/nip_oa.rs:268`; `buzz/schema/types/member_role.sql:1`; `buzz/crates/buzz-relay/src/handlers/channel_authz.rs:202`; `buzz/migrations/0001_initial_schema.sql:169`; `buzz/crates/buzz-relay/src/api/mod.rs:754`; `buzz/crates/buzz-core/src/channel.rs:627`; `buzz/crates/buzz-relay/src/handlers/event.rs:1598`; `buzz/crates/buzz-relay/src/handlers/side_effects.rs:1907`; `buzz/migrations/0102_drop_tenant_reference_fks.sql:65`; `ev/buzz_map.txt`; `buzz/crates/buzz-core/src/kind.rs:92`; `AgentVerse-OS/agents/src/main.rs:119`; `ev/buzz_bridge_result.txt`

**Search record**: `bench/reuse/agents.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: Buzz + AgentVerse engines + AURORA bridge; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/agents/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/agents/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/agents/` and imports only the contracts named above.
