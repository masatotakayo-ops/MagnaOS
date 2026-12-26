# Tasks: Interface matches Design Master v1 screen by screen

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/fidelity/` and import `aurora_contracts.events`, `aurora_contracts.settings`, `aurora_contracts.adapters.tauri`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.events`, `aurora_contracts.settings`, `aurora_contracts.adapters.tauri` is broken, in `tests/contract/test_fidelity.py`
- [ ] T003 [US1] Implement Interface matches Design Master v1 screen by screen: Interface matches Design Master v1 screen by screen in `aurora/services/fidelity/`
- [ ] T004 [US1] Close the gap. Restyling the AgentVerse desktop in place would fork it; a separate client over the APIs does not. That client is large work.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_fidelity_ask.py`
- [ ] T006 [US2] Register the actions of Interface matches Design Master v1 screen by screen with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
