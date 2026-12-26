# Tasks: Operability layer: capability cards, coverage score, fully operable badge

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/opcap/` and import `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_opcap.py`
- [ ] T003 [US1] Implement Operability layer: capability cards in `aurora/services/opcap/`
- [ ] T004 [US1] Implement Operability layer: coverage score in `aurora/services/opcap/`
- [ ] T005 [US1] Implement Operability layer: fully operable badge in `aurora/services/opcap/`
- [ ] T006 [US1] Close the gap. Nothing maps or scores app functions.
- [ ] T007 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_opcap_ask.py`
- [ ] T008 [US2] Register the actions of Operability layer with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
