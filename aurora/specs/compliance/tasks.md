# Tasks: Compliance: retention, legal holds, eDiscovery, consent, audit export

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/compliance/` and import `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.buzz`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.buzz` is broken, in `tests/contract/test_compliance.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_compliance_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_compliance.py`
- [ ] T005 [US1] Judge the cached reuse-first search in `bench/reuse/compliance.json`; write no new code until it shows nothing suitable or an adoption is chosen
- [ ] T006 [US1] Implement Compliance: retention in `aurora/services/compliance/`
- [ ] T007 [US1] Implement Compliance: legal holds in `aurora/services/compliance/`
- [ ] T008 [US1] Implement Compliance: eDiscovery in `aurora/services/compliance/`
- [ ] T009 [US1] Implement Compliance: consent in `aurora/services/compliance/`
- [ ] T010 [US1] Implement Compliance: audit export in `aurora/services/compliance/`
- [ ] T011 [US1] Test that fails while this gap is open. Missing: retention, legal holds, eDiscovery, consent, export.
- [ ] T012 [US1] Close the gap. Missing: retention, legal holds, eDiscovery, consent, export.
- [ ] T013 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_compliance_ask.py`
- [ ] T014 [US2] Register the actions of Compliance with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
