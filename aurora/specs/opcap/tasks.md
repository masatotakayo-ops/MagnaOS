# Tasks: Operability layer: capability cards, coverage score, fully operable badge

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/opcap/` and import `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_opcap.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_opcap_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_opcap.py`
- [ ] T005 [US1] Judge the cached reuse-first search in `bench/reuse/opcap.json`; write no new code until it shows nothing suitable or an adoption is chosen
- [ ] T006 [US1] Implement Operability layer: capability cards in `aurora/services/opcap/`
- [ ] T007 [US1] Implement Operability layer: coverage score in `aurora/services/opcap/`
- [ ] T008 [US1] Implement Operability layer: fully operable badge in `aurora/services/opcap/`
- [ ] T009 [US1] Test that fails while this gap is open. Nothing maps or scores app functions.
- [ ] T010 [US1] Close the gap. Nothing maps or scores app functions.
- [ ] T011 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_opcap_ask.py`
- [ ] T012 [US2] Register the actions of Operability layer with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
