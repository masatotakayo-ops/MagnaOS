# Tasks: Earned autonomy: Propose, Act with review, Act and report

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/autonomy/` and import `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.settings`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.settings` is broken, in `tests/contract/test_autonomy.py`
- [ ] T003 [US1] Implement Earned autonomy: Propose in `aurora/services/autonomy/`
- [ ] T004 [US1] Implement Earned autonomy: Act with review in `aurora/services/autonomy/`
- [ ] T005 [US1] Implement Earned autonomy: Act and report in `aurora/services/autonomy/`
- [ ] T006 [US1] Close the gap. No trust levels in AgentVerse.
- [ ] T007 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_autonomy_ask.py`
- [ ] T008 [US2] Register the actions of Earned autonomy with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
