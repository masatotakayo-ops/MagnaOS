# Tasks: 11 Scapes and HUMAIN Signature theme, Pro mode

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/scapes/` and import `aurora_contracts.settings`, `aurora_contracts.events`, `aurora_contracts.adapters.tauri`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.settings`, `aurora_contracts.events`, `aurora_contracts.adapters.tauri` is broken, in `tests/contract/test_scapes.py`
- [ ] T003 [US1] Implement 11 Scapes and HUMAIN Signature theme, Pro mode: 11 Scapes and HUMAIN Signature theme, Pro mode in `aurora/services/scapes/`
- [ ] T004 [US1] Close the gap. The 11 Scapes and the Signature theme do not exist.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_scapes_ask.py`
- [ ] T006 [US2] Register the actions of 11 Scapes and HUMAIN Signature theme, Pro mode with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
