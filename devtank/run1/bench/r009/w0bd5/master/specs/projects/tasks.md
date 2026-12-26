# Tasks: Projects as sealed containers with project tools

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/projects/` and import `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_projects.py`
- [ ] T003 [US1] Implement Projects as sealed containers with project tools: Projects as sealed containers with project tools in `aurora/services/projects/`
- [ ] T004 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_projects_ask.py`
- [ ] T005 [US2] Register the actions of Projects as sealed containers with project tools with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
