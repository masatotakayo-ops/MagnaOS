# Tasks: The gate: capabilities instead of addresses

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/gate/` and import `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_gate.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_gate_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_gate.py`
- [ ] T005 [US1] Implement The gate: capabilities instead of addresses in `aurora/services/gate/`
- [ ] T006 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_gate_ask.py`
- [ ] T007 [US2] Register the actions of The gate with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
