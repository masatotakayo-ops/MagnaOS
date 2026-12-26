# Tasks: Admin center: people, roles, permissions, desktops, agents, devices, policies

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/admincenter/` and import `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.keycloak`, `aurora_contracts.adapters.buzz`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.keycloak`, `aurora_contracts.adapters.buzz`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_admincenter.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_admincenter_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_admincenter.py`
- [ ] T005 [US1] Judge the cached reuse-first search in `bench/reuse/admincenter.json`; write no new code until it shows nothing suitable or an adoption is chosen
- [ ] T006 [US1] Implement Admin center: people in `aurora/services/admincenter/`
- [ ] T007 [US1] Implement Admin center: roles in `aurora/services/admincenter/`
- [ ] T008 [US1] Implement Admin center: permissions in `aurora/services/admincenter/`
- [ ] T009 [US1] Implement Admin center: desktops in `aurora/services/admincenter/`
- [ ] T010 [US1] Implement Admin center: agents in `aurora/services/admincenter/`
- [ ] T011 [US1] Implement Admin center: devices in `aurora/services/admincenter/`
- [ ] T012 [US1] Implement Admin center: policies in `aurora/services/admincenter/`
- [ ] T013 [US1] Test that fails while this gap is open. No manager field (org chart) and no seat licence.
- [ ] T014 [US1] Close the gap. No manager field (org chart) and no seat licence.
- [ ] T015 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_admincenter_ask.py`
- [ ] T016 [US2] Register the actions of Admin center with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
