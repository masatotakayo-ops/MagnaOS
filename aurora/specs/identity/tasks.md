# Tasks: Sign-in: email with passkeys, Entra ID, Active Directory, Google; directory sync

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/identity/` and import `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.keycloak`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.keycloak` is broken, in `tests/contract/test_identity.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_identity_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_identity.py`
- [ ] T005 [US1] Judge the cached reuse-first search in `bench/reuse/identity.json`; write no new code until it shows nothing suitable or an adoption is chosen
- [ ] T006 [US1] Implement Sign-in: email with passkeys in `aurora/services/identity/`
- [ ] T007 [US1] Implement Sign-in: Entra ID in `aurora/services/identity/`
- [ ] T008 [US1] Implement Sign-in: Active Directory in `aurora/services/identity/`
- [ ] T009 [US1] Implement Sign-in: Google; directory sync in `aurora/services/identity/`
- [ ] T010 [US1] Test that fails while this gap is open. Missing: the proxy; app, preview, and Coder routes are not covered by it.
- [ ] T011 [US1] Close the gap. Missing: the proxy; app, preview, and Coder routes are not covered by it.
- [ ] T012 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_identity_ask.py`
- [ ] T013 [US2] Register the actions of Sign-in with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
