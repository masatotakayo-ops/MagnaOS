# Tasks: Activity: now, live, scheduled, done, improved

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/activity/` and import `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.noca`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.noca` is broken, in `tests/contract/test_activity.py`
- [ ] T003 [US1] Implement Activity: now in `aurora/services/activity/`
- [ ] T004 [US1] Implement Activity: live in `aurora/services/activity/`
- [ ] T005 [US1] Implement Activity: scheduled in `aurora/services/activity/`
- [ ] T006 [US1] Implement Activity: done in `aurora/services/activity/`
- [ ] T007 [US1] Implement Activity: improved in `aurora/services/activity/`
- [ ] T008 [US1] Close the gap. Missing: one view of now, live, scheduled, done, improved.
- [ ] T009 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_activity_ask.py`
- [ ] T010 [US2] Register the actions of Activity with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
