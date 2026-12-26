# Tasks: Groups: chat, threads, forums, canvases

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/groups/` and import `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.buzz`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.buzz` is broken, in `tests/contract/test_groups.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_groups_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_groups.py`
- [ ] T005 [US1] Judge the cached reuse-first search in `bench/reuse/groups.json`; write no new code until it shows nothing suitable or an adoption is chosen
- [ ] T006 [US1] Implement Groups: chat in `aurora/services/groups/`
- [ ] T007 [US1] Implement Groups: threads in `aurora/services/groups/`
- [ ] T008 [US1] Implement Groups: forums in `aurora/services/groups/`
- [ ] T009 [US1] Implement Groups: canvases in `aurora/services/groups/`
- [ ] T010 [US1] Test that fails while this gap is open. Missing: AURORA groups service and client screen.
- [ ] T011 [US1] Close the gap. Missing: AURORA groups service and client screen.
- [ ] T012 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_groups_ask.py`
- [ ] T013 [US2] Register the actions of Groups with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
