# Tasks: Event contract: sounds and visuals for every engine event

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/events/` and import `aurora_contracts.events`, `aurora_contracts.settings`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.events`, `aurora_contracts.settings` is broken, in `tests/contract/test_events.py`
- [ ] T003 [US1] Implement Event contract: sounds and visuals for every engine event in `aurora/services/events/`
- [ ] T004 [US1] Close the gap. The desktop plays no sounds.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_events_ask.py`
- [ ] T006 [US2] Register the actions of Event contract with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
