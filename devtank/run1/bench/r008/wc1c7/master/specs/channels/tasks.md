# Tasks: Notification channels

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/channels/` and import `aurora_contracts.events`, `aurora_contracts.settings`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.events`, `aurora_contracts.settings`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_channels.py`
- [ ] T003 [US1] Implement Notification channels: Notification channels in `aurora/services/channels/`
- [ ] T004 [US1] Close the gap. Missing: a run here.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_channels_ask.py`
- [ ] T006 [US2] Register the actions of Notification channels with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
