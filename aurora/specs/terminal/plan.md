# Implementation Plan: Terminal in project tools

**Branch**: `013-terminal` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Summary

Terminal in project tools is delivered by AgentVerse agentd. Today the gap matrix marks it covered. The adopted interface exists; write only the glue.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse agentd

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): PTY websocket

**Evidence** (from the gap matrix): `AgentVerse-OS/agentd/src/pty.rs:73`; `AgentVerse-OS/cloudd/src/api.rs:155`; `AgentVerse-OS/agentd/src/pty.rs:72`; `AgentVerse-OS/agentd/src/main.rs:306`; `AgentVerse-OS/cloudd/src/api.rs:497`; `AgentVerse-OS/agentd/src/main.rs:121`; `AgentVerse-OS/agentd/src/main.rs:439`; `ev/proof/chains.txt`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse agentd; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/terminal/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/terminal/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/terminal/` and imports only the contracts named above.
