# Tasks: Files across projects

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/files/` and import `aurora_contracts.permissions`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_files.py`
- [ ] T003 [US1] Implement Files across projects: Files across projects in `aurora/services/files/`
- [ ] T004 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_files_ask.py`
- [ ] T005 [US2] Register the actions of Files across projects with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
