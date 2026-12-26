# Tasks: Artifacts: documents, sheets, decks, apps, code, media with versions

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/artifacts/` and import `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.buzz`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.buzz` is broken, in `tests/contract/test_artifacts.py`
- [ ] T003 [US1] Implement Artifacts: documents in `aurora/services/artifacts/`
- [ ] T004 [US1] Implement Artifacts: sheets in `aurora/services/artifacts/`
- [ ] T005 [US1] Implement Artifacts: decks in `aurora/services/artifacts/`
- [ ] T006 [US1] Implement Artifacts: apps in `aurora/services/artifacts/`
- [ ] T007 [US1] Implement Artifacts: code in `aurora/services/artifacts/`
- [ ] T008 [US1] Implement Artifacts: media with versions in `aurora/services/artifacts/`
- [ ] T009 [US1] Close the gap. No versioned artifact model.
- [ ] T010 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_artifacts_ask.py`
- [ ] T011 [US2] Register the actions of Artifacts with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
