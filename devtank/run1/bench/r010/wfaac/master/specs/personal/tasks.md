# Tasks: Personal mode: the person is the Owner

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/personal/` and import `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_personal.py`
- [ ] T003 [US1] Implement Personal mode: the person is the Owner in `aurora/services/personal/`
- [ ] T004 [US1] Close the gap. Missing: an Owner account and role.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_personal_ask.py`
- [ ] T006 [US2] Register the actions of Personal mode with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
