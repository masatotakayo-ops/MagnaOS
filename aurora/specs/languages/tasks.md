# Tasks: Languages: English, Arabic right to left, Russian, Ukrainian, Spanish

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/languages/` and import `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.tauri`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.tauri`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_languages.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_languages_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_languages.py`
- [ ] T005 [US1] Judge the cached reuse-first search in `bench/reuse/languages.json`; write no new code until it shows nothing suitable or an adoption is chosen
- [ ] T006 [US1] Implement Languages: English in `aurora/services/languages/`
- [ ] T007 [US1] Implement Languages: Arabic right to left in `aurora/services/languages/`
- [ ] T008 [US1] Implement Languages: Russian in `aurora/services/languages/`
- [ ] T009 [US1] Implement Languages: Ukrainian in `aurora/services/languages/`
- [ ] T010 [US1] Implement Languages: Spanish in `aurora/services/languages/`
- [ ] T011 [US1] Test that fails while this gap is open. Missing: Arabic and right to left layout.
- [ ] T012 [US1] Close the gap. Missing: Arabic and right to left layout.
- [ ] T013 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_languages_ask.py`
- [ ] T014 [US2] Register the actions of Languages with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
