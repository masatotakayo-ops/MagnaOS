# Tasks: Workforce wall of all workers

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/wall/` and import `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.noca`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.noca` is broken, in `tests/contract/test_wall.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_wall_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_wall.py`
- [ ] T005 [US1] Judge the cached reuse-first search in `bench/reuse/wall.json`; write no new code until it shows nothing suitable or an adoption is chosen
- [ ] T006 [US1] Implement Workforce wall of all workers in `aurora/services/wall/`
- [ ] T007 [US1] Test that fails while this gap is open. Missing: the AURORA wall service that joins VM, sandbox, and task records.
- [ ] T008 [US1] Close the gap. Missing: the AURORA wall service that joins VM, sandbox, and task records.
- [ ] T009 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_wall_ask.py`
- [ ] T010 [US2] Register the actions of Workforce wall of all workers with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
