# Tasks: Voice: hold to talk, read aloud, on the server

**Input**: [Design documents](./)

**Prerequisites**: plan.md, spec.md

## Phase 1: Setup (Shared Infrastructure)

- [ ] T001 Create `aurora/services/voice/` and import `aurora_contracts.events`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.livekit`, `aurora_contracts.adapters.tauri`, `aurora_contracts.adapters.agentverse`

## Phase 3: User Story 1 and User Story 2

Tests come first and must fail before the code is written.

- [ ] T002 [US1] Contract test that fails when `aurora_contracts.events`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.livekit`, `aurora_contracts.adapters.tauri`, `aurora_contracts.adapters.agentverse` is broken, in `tests/contract/test_voice.py`
- [ ] T003 [US1] Test that fails when an unauthenticated call is not refused or an effect skips the gate, in `tests/contract/test_voice_gate.py`
- [ ] T004 [US1] Test that fails when the interface named in plan.md does not answer as the plan says, in `tests/contract/test_voice.py`
- [ ] T005 [US1] Judge the cached reuse-first search in `bench/reuse/voice.json`; write no new code until it shows nothing suitable or an adoption is chosen
- [ ] T006 [US1] Implement Voice: hold to talk in `aurora/services/voice/`
- [ ] T007 [US1] Implement Voice: read aloud in `aurora/services/voice/`
- [ ] T008 [US1] Implement Voice: on the server in `aurora/services/voice/`
- [ ] T009 [US1] Test that fails while this gap is open. Missing: speech models on the server and hold-to-talk for the whole system.
- [ ] T010 [US1] Close the gap. Missing: speech models on the server and hold-to-talk for the whole system.
- [ ] T011 [US2] Contract test that each screen action has an assistant action by text and by voice, in `tests/contract/test_voice_ask.py`
- [ ] T012 [US2] Register the actions of Voice with the assistant and the gate

## Dependencies & Execution Order

The contracts exist before T001. Story 2 follows story 1.
