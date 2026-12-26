# Tasks: Budgets per job, agent, and desktop with warnings

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/budgets/` and import `aurora_contracts.job`, `aurora_contracts.settings`, `aurora_contracts.events`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.job`, `aurora_contracts.settings`, `aurora_contracts.events`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_budgets.py`
- [ ] T003 [US1] Implement Budgets per job, agent, and desktop with warnings: Budgets per job, agent, and desktop with warnings in `aurora/services/budgets/`
- [ ] T004 [US1] Close the gap. Missing: per job, per agent, per desktop.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_budgets_ask.py`
- [ ] T006 [US2] Register the actions of Budgets per job, agent, and desktop with warnings with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
