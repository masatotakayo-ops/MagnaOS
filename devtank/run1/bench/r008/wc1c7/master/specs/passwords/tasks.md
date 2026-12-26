# Tasks: Passwords and access: keys agents never see

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/passwords/` and import `aurora_contracts.permissions`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_passwords.py`
- [ ] T003 [US1] Implement Passwords and access: keys agents never see in `aurora/services/passwords/`
- [ ] T004 [US1] Close the gap. Missing: the same for every app credential; the reveal route returns app passwords and has no authorization without the proxy.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_passwords_ask.py`
- [ ] T006 [US2] Register the actions of Passwords and access with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
