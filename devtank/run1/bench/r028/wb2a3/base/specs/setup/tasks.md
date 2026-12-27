# Tasks: First-run wizard, company and just me paths

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/setup/` and import `aurora_contracts.settings`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.keycloak`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.settings`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.keycloak` is broken, in `tests/contract/test_setup.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_setup_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_setup.py`
- [ ] T005 [US1] Test that fails when setup does not download NOCA's GPL archives from the publisher, or Redis is not 7.2
- [ ] T006 [US1] Make the installation package download NOCA's GPL archives from their publisher automatically during setup, with no customer step
- [ ] T007 [US1] Pin Redis to 7.2 in the installation package
- [ ] T008 [US1] Judge the cached reuse-first search in `bench/reuse/setup.json`; write no new code until it shows nothing suitable or an adoption is chosen
- [ ] T009 [US1] Implement First-run wizard, company and just me paths in `aurora/services/setup/`
- [ ] T010 [US1] Test that fails while this gap is open. Missing: company and just-me paths.
- [ ] T011 [US1] Close the gap. Missing: company and just-me paths.
- [ ] T012 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_setup_ask.py`
- [ ] T013 [US2] Register the actions of First-run wizard, company and just me paths with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
