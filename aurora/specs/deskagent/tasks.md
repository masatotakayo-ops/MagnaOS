# Tasks: Desktop agent: Freefall connected, Skyfall offline

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/deskagent/` and import `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.freefall`, `aurora_contracts.adapters.skyfall`, `aurora_contracts.adapters.hover`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.freefall`, `aurora_contracts.adapters.skyfall`, `aurora_contracts.adapters.hover` is broken, in `tests/contract/test_deskagent.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_deskagent_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_deskagent.py`
- [ ] T005 [US1] Judge the cached reuse-first search in `bench/reuse/deskagent.json`; write no new code until it shows nothing suitable or an adoption is chosen
- [ ] T006 [US1] Implement Desktop agent: Freefall connected in `aurora/services/deskagent/`
- [ ] T007 [US1] Implement Desktop agent: Skyfall offline in `aurora/services/deskagent/`
- [ ] T008 [US1] Test that fails while this gap is open. Missing: one AURORA Device Bridge per computer, one authenticated brain per person, and a connected-client check.
- [ ] T009 [US1] Close the gap. Missing: one AURORA Device Bridge per computer, one authenticated brain per person, and a connected-client check.
- [ ] T010 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_deskagent_ask.py`
- [ ] T011 [US2] Register the actions of Desktop agent with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
