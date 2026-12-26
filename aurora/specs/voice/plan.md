# Implementation Plan: Voice: hold to talk, read aloud, on the server

**Branch**: `030-voice` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.events`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.livekit`, `aurora_contracts.adapters.tauri`, `aurora_contracts.adapters.agentverse`

## Summary

Voice is delivered by AgentVerse voice + local speech server + AURORA. Today the gap matrix marks it partial. Missing: speech models on the server and hold-to-talk for the whole system.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse voice + local speech server + AURORA

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): POST `/agents/api/voice/transcribe`, speak. Checked: POST `/agents/api/voice/transcribe` (public, behind proxy) `AgentVerse-OS/agents/src/main.rs:158`; POST `/agents/api/voice/speak` (public, behind proxy) `AgentVerse-OS/agents/src/main.rs:157`

**Evidence** (from the gap matrix): `AgentVerse-OS/agents/src/main.rs:158`; `AgentVerse-OS/agents/src/main.rs:157`; `freefall/src/freefall/audio/local_speech.py:4`

**Search record**: `bench/reuse/voice.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse voice + local speech server + AURORA; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/voice/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/voice/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/voice/` and imports only the contracts named above.
