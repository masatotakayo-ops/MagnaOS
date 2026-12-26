# Tasks: App Store of 978 apps with install, links, snapshots, repair

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/store/` and import `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_store.py`
- [ ] T003 [US1] Implement App Store of 978 apps with install, links, snapshots, repair: App Store of 978 apps with install, links, snapshots, repair in `aurora/services/store/`
- [ ] T004 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_store_ask.py`
- [ ] T005 [US2] Register the actions of App Store of 978 apps with install, links, snapshots, repair with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
