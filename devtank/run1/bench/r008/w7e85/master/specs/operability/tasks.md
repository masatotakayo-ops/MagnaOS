# Tasks: Every app fully operable by asking AURORA and by voice

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/operability/` and import `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.events`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.events` is broken, in `tests/contract/test_operability.py`
- [ ] T003 [US1] Implement Every app fully operable by asking AURORA and by voice: Every app fully operable by asking AURORA and by voice in `aurora/services/operability/`
- [ ] T004 [US1] Close the gap. AgentVerse states it is not voice controlled.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_operability_ask.py`
- [ ] T006 [US2] Register the actions of Every app fully operable by asking AURORA and by voice with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
