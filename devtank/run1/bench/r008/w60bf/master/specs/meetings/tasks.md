# Tasks: Meetings: start now, schedule, agents join, captions, notes

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/meetings/` and import `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.adapters.livekit`, `aurora_contracts.adapters.livekit_agents`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.adapters.livekit`, `aurora_contracts.adapters.livekit_agents` is broken, in `tests/contract/test_meetings.py`
- [ ] T003 [US1] Implement Meetings: start now in `aurora/services/meetings/`
- [ ] T004 [US1] Implement Meetings: schedule in `aurora/services/meetings/`
- [ ] T005 [US1] Implement Meetings: agents join in `aurora/services/meetings/`
- [ ] T006 [US1] Implement Meetings: captions in `aurora/services/meetings/`
- [ ] T007 [US1] Implement Meetings: notes in `aurora/services/meetings/`
- [ ] T008 [US1] Close the gap. Missing: scheduling, notes, consent notice; recording needs LiveKit Egress (not cloned).
- [ ] T009 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_meetings_ask.py`
- [ ] T010 [US2] Register the actions of Meetings with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
