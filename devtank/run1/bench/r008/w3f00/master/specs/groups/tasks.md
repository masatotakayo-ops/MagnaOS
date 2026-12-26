# Tasks: Groups: chat, threads, forums, canvases

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/groups/` and import `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.adapters.buzz`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.adapters.buzz` is broken, in `tests/contract/test_groups.py`
- [ ] T003 [US1] Implement Groups: chat in `aurora/services/groups/`
- [ ] T004 [US1] Implement Groups: threads in `aurora/services/groups/`
- [ ] T005 [US1] Implement Groups: forums in `aurora/services/groups/`
- [ ] T006 [US1] Implement Groups: canvases in `aurora/services/groups/`
- [ ] T007 [US1] Close the gap. Missing: AURORA groups service and client screen.
- [ ] T008 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_groups_ask.py`
- [ ] T009 [US2] Register the actions of Groups with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
