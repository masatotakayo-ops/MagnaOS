# Tasks: Five-question safety gate on every effect

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/safety/` and import `aurora_contracts.permissions`, `aurora_contracts.adapters.hover`, `aurora_contracts.adapters.noca`, `aurora_contracts.adapters.openshell`, `aurora_contracts.adapters.freefall`, `aurora_contracts.adapters.nemo`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.adapters.hover`, `aurora_contracts.adapters.noca`, `aurora_contracts.adapters.openshell`, `aurora_contracts.adapters.freefall`, `aurora_contracts.adapters.nemo` is broken, in `tests/contract/test_safety.py`
- [ ] T003 [US1] Implement Five-question safety gate on every effect: Five-question safety gate on every effect in `aurora/services/safety/`
- [ ] T004 [US1] Close the gap. Missing: one gate on every effect.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_safety_ask.py`
- [ ] T006 [US2] Register the actions of Five-question safety gate on every effect with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
