# Tasks: Voice: hold to talk, read aloud, on the server

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/voice/` and import `aurora_contracts.events`, `aurora_contracts.settings`, `aurora_contracts.adapters.livekit`, `aurora_contracts.adapters.tauri`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.events`, `aurora_contracts.settings`, `aurora_contracts.adapters.livekit`, `aurora_contracts.adapters.tauri`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_voice.py`
- [ ] T003 [US1] Implement Voice: hold to talk in `aurora/services/voice/`
- [ ] T004 [US1] Implement Voice: read aloud in `aurora/services/voice/`
- [ ] T005 [US1] Implement Voice: on the server in `aurora/services/voice/`
- [ ] T006 [US1] Close the gap. Missing: speech models on the server and hold-to-talk for the whole system.
- [ ] T007 [US2] Contract test that each screen action has an assistant action, in `tests/contract/test_voice_ask.py`
- [ ] T008 [US2] Register the actions of Voice with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
