# Tasks: First-run wizard, company and just me paths

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/setup/` and import `aurora_contracts.settings`, `aurora_contracts.permissions`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.keycloak`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.settings`, `aurora_contracts.permissions`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.keycloak` is broken, in `tests/contract/test_setup.py`
- [ ] T003 [US1] Implement First-run wizard, company and just me paths: First-run wizard, company and just me paths in `aurora/services/setup/`
- [ ] T004 [US1] Close the gap. Missing: company and just-me paths.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_setup_ask.py`
- [ ] T006 [US2] Register the actions of First-run wizard, company and just me paths with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
