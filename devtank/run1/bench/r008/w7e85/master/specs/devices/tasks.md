# Tasks: Devices and the phone app

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/devices/` and import `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.tauri`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.tauri` is broken, in `tests/contract/test_devices.py`
- [ ] T003 [US1] Implement Devices and the phone app: Devices and the phone app in `aurora/services/devices/`
- [ ] T004 [US1] Close the gap. Missing: Tauri shell, phone app packaging, and a device list.
- [ ] T005 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_devices_ask.py`
- [ ] T006 [US2] Register the actions of Devices and the phone app with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
