# Tasks: Languages: English, Arabic right to left, Russian, Ukrainian, Spanish

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/languages/` and import `aurora_contracts.settings`, `aurora_contracts.adapters.tauri`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.settings`, `aurora_contracts.adapters.tauri`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_languages.py`
- [ ] T003 [US1] Implement Languages: English in `aurora/services/languages/`
- [ ] T004 [US1] Implement Languages: Arabic right to left in `aurora/services/languages/`
- [ ] T005 [US1] Implement Languages: Russian in `aurora/services/languages/`
- [ ] T006 [US1] Implement Languages: Ukrainian in `aurora/services/languages/`
- [ ] T007 [US1] Implement Languages: Spanish in `aurora/services/languages/`
- [ ] T008 [US1] Close the gap. Missing: Arabic and right to left layout.
- [ ] T009 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_languages_ask.py`
- [ ] T010 [US2] Register the actions of Languages with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
