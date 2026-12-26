# Tasks: One Settings app: scopes, locks, search, history and undo, by asking

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/settings/` and import `aurora_contracts.settings`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.keycloak`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.settings`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.keycloak` is broken, in `tests/contract/test_settings.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_settings_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_settings.py`
- [ ] T005 [US1] Judge the cached reuse-first search in `bench/reuse/settings.json`; write no new code until it shows nothing suitable or an adoption is chosen
- [ ] T006 [US1] Implement One Settings app: scopes in `aurora/services/settings/`
- [ ] T007 [US1] Implement One Settings app: locks in `aurora/services/settings/`
- [ ] T008 [US1] Implement One Settings app: search in `aurora/services/settings/`
- [ ] T009 [US1] Implement One Settings app: history and undo in `aurora/services/settings/`
- [ ] T010 [US1] Implement One Settings app: by asking in `aurora/services/settings/`
- [ ] T011 [US1] Test that fails while this gap is open. Keycloak (documentation, not run): users, credentials, identity providers, realm policy. AgentVerse: two whole-server documents, backups, update channel, app environment settings; no scopes, locks, history, or undo. AURORA writes the store for 71 settings, the scope and lock rules, search, history, undo, and every write-through. 25 mockup source labels name an adopted component that does not hold the setting (10 AgentVerse, 6 LiveKit, 5 Tauri).
- [ ] T012 [US1] Close the gap. Keycloak (documentation, not run): users, credentials, identity providers, realm policy. AgentVerse: two whole-server documents, backups, update channel, app environment settings; no scopes, locks, history, or undo. AURORA writes the store for 71 settings, the scope and lock rules, search, history, undo, and every write-through. 25 mockup source labels name an adopted component that does not hold the setting (10 AgentVerse, 6 LiveKit, 5 Tauri).
- [ ] T013 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_settings_ask.py`
- [ ] T014 [US2] Register the actions of One Settings app with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
