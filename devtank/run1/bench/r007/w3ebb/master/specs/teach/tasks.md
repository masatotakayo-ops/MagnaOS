# Tasks: Teach by showing: record, turn into routine, replay check

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/teach/` and import `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.adapters.freefall`, `aurora_contracts.adapters.noca`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.adapters.freefall`, `aurora_contracts.adapters.noca` is broken, in `tests/contract/test_teach.py`
- [ ] T003 [US1] Implement Teach by showing: record in `aurora/services/teach/`
- [ ] T004 [US1] Implement Teach by showing: turn into routine in `aurora/services/teach/`
- [ ] T005 [US1] Implement Teach by showing: replay check in `aurora/services/teach/`
- [ ] T006 [US1] Close the gap. Missing: recording a person's own demonstration and a sealed replay check.
- [ ] T007 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_teach_ask.py`
- [ ] T008 [US2] Register the actions of Teach by showing with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
