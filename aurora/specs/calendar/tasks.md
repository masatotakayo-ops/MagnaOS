# Tasks: Calendar sync and find a time across people and agents

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/calendar/` and import `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_calendar.py`
- [ ] T003 [US1] Implement Calendar sync and find a time across people and agents: Calendar sync and find a time across people and agents in `aurora/services/calendar/`
- [ ] T004 [US1] Close the gap. Store has a CalDAV server app only; no sync or find-a-time.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_calendar_ask.py`
- [ ] T006 [US2] Register the actions of Calendar sync and find a time across people and agents with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
