# Implementation Plan: Meetings: start now, schedule, agents join, captions, notes

**Branch**: `008-meetings` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.livekit`, `aurora_contracts.adapters.livekit_agents`

## Summary

Meetings is delivered by LiveKit server + LiveKit agents + AURORA meeting service. Today the gap matrix marks it partial. Missing: scheduling, notes, consent notice; recording needs LiveKit Egress (not cloned).

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: LiveKit server + LiveKit agents + AURORA meeting service

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): RoomService CreateRoom, ListParticipants; AgentSession. Checked: LiveKit RoomService.CreateRoom (public) `livekit/pkg/service/roomservice.go:82`; LiveKit webhook participant_joined (public) `livekit/pkg/telemetry/events.go:123`

**Evidence** (from the gap matrix): `livekit/pkg/service/roomservice.go:82`; `livekit/pkg/service/roomservice.go:194`; `agents/livekit-agents/livekit/agents/voice/agent_session.py:405`; `livekit/pkg/telemetry/events.go:123`

**Search record**: `bench/reuse/meetings.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: LiveKit server + LiveKit agents + AURORA meeting service; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/meetings/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/meetings/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/meetings/` and imports only the contracts named above.
