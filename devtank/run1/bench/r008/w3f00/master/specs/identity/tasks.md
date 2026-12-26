# Tasks: Sign-in: email with passkeys, Entra ID, Active Directory, Google; directory sync

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/identity/` and import `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.front`, `aurora_contracts.adapters.keycloak`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.front`, `aurora_contracts.adapters.keycloak` is broken, in `tests/contract/test_identity.py`
- [ ] T003 [US1] Implement Sign-in: email with passkeys in `aurora/services/identity/`
- [ ] T004 [US1] Implement Sign-in: Entra ID in `aurora/services/identity/`
- [ ] T005 [US1] Implement Sign-in: Active Directory in `aurora/services/identity/`
- [ ] T006 [US1] Implement Sign-in: Google; directory sync in `aurora/services/identity/`
- [ ] T007 [US1] Close the gap. Missing: the proxy; app, preview, and Coder routes are not covered by it.
- [ ] T008 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_identity_ask.py`
- [ ] T009 [US2] Register the actions of Sign-in with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
