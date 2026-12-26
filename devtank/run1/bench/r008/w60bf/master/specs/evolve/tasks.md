# Tasks: Evolve: notice repeats, improve under locked tests, admin approval

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/evolve/` and import `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_evolve.py`
- [ ] T003 [US1] Implement Evolve: notice repeats in `aurora/services/evolve/`
- [ ] T004 [US1] Implement Evolve: improve under locked tests in `aurora/services/evolve/`
- [ ] T005 [US1] Implement Evolve: admin approval in `aurora/services/evolve/`
- [ ] T006 [US1] Close the gap. Missing: repeat detection, locked tests, admin approval by role.
- [ ] T007 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_evolve_ask.py`
- [ ] T008 [US2] Register the actions of Evolve with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
