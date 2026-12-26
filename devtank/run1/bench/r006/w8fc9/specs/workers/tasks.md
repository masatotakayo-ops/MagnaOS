# Tasks: Screen workers in sealed sandboxes with Watch

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/workers/` and import `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.adapters.noca`, `aurora_contracts.adapters.openshell`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.adapters.noca`, `aurora_contracts.adapters.openshell` is broken, in `tests/contract/test_workers.py`
- [ ] T003 [US1] Implement Screen workers in sealed sandboxes with Watch: Screen workers in sealed sandboxes with Watch in `aurora/services/workers/`
- [ ] T004 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_workers_ask.py`
- [ ] T005 [US2] Register the actions of Screen workers in sealed sandboxes with Watch with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
