# Tasks: Local models by default; cloud only for unclassified work, labelled, per desktop

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/models/` and import `aurora_contracts.settings`, `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.settings`, `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_models.py`
- [ ] T003 [US1] Implement Local models by default; cloud only for unclassified work, labelled, per desktop: Local models by default; cloud only for unclassified work, labelled, per desktop in `aurora/services/models/`
- [ ] T004 [US1] Close the gap. Missing: classification rule, cloud labelling, per-desktop policy, NIM.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_models_ask.py`
- [ ] T006 [US2] Register the actions of Local models by default; cloud only for unclassified work, labelled, per desktop with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
