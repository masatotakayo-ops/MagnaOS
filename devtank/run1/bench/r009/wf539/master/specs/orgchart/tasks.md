# Tasks: Org chart from the directory

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/orgchart/` and import `aurora_contracts.permissions`, `aurora_contracts.adapters.keycloak`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.adapters.keycloak` is broken, in `tests/contract/test_orgchart.py`
- [ ] T003 [US1] Implement Org chart from the directory: Org chart from the directory in `aurora/services/orgchart/`
- [ ] T004 [US1] Close the gap. No chart is drawn by any component.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_orgchart_ask.py`
- [ ] T006 [US2] Register the actions of Org chart from the directory with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
