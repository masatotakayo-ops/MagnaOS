# Tasks: Air-gapped mode with signed offline bundles

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/airgap/` and import `aurora_contracts.settings`, `aurora_contracts.job`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.settings`, `aurora_contracts.job`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_airgap.py`
- [ ] T003 [US1] Implement Air-gapped mode with signed offline bundles: Air-gapped mode with signed offline bundles in `aurora/services/airgap/`
- [ ] T004 [US1] Close the gap. Missing: signatures, offline app images and models.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_airgap_ask.py`
- [ ] T006 [US2] Register the actions of Air-gapped mode with signed offline bundles with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
