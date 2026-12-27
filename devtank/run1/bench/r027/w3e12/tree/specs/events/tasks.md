# Tasks: Event contract: sounds and visuals for every engine event

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/events/` and import `aurora_contracts.events`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.events`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front` is broken, in `tests/contract/test_events.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_events_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_events.py`
- [ ] T005 [US1] Judge the cached reuse-first search in `bench/reuse/events.json`; write no new code until it shows nothing suitable or an adoption is chosen
- [ ] T006 [US1] Implement Event contract: sounds and visuals for every engine event in `aurora/services/events/`
- [ ] T007 [US1] Test that fails while this gap is open. The desktop plays no sounds.
- [ ] T008 [US1] Close the gap. The desktop plays no sounds.
- [ ] T009 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_events_ask.py`
- [ ] T010 [US2] Register the actions of Event contract with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
