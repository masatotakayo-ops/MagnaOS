# Tasks: Artifacts: documents, sheets, decks, apps, code, media with versions

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/artifacts/` and import `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.buzz`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.buzz` is broken, in `tests/contract/test_artifacts.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_artifacts_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_artifacts.py`
- [ ] T005 [US1] Judge the cached reuse-first search in `bench/reuse/artifacts.json`; write no new code until it shows nothing suitable or an adoption is chosen
- [ ] T006 [US1] Implement Artifacts: documents in `aurora/services/artifacts/`
- [ ] T007 [US1] Implement Artifacts: sheets in `aurora/services/artifacts/`
- [ ] T008 [US1] Implement Artifacts: decks in `aurora/services/artifacts/`
- [ ] T009 [US1] Implement Artifacts: apps in `aurora/services/artifacts/`
- [ ] T010 [US1] Implement Artifacts: code in `aurora/services/artifacts/`
- [ ] T011 [US1] Implement Artifacts: media with versions in `aurora/services/artifacts/`
- [ ] T012 [US1] Test that fails while this gap is open. No versioned artifact model.
- [ ] T013 [US1] Close the gap. No versioned artifact model.
- [ ] T014 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_artifacts_ask.py`
- [ ] T015 [US2] Register the actions of Artifacts with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
