# Implementation Plan: Desktop agent: Freefall connected, Skyfall offline

**Branch**: `029-deskagent` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.freefall`, `aurora_contracts.adapters.skyfall`, `aurora_contracts.adapters.hover`

## Summary

Desktop agent is delivered by Freefall (MCP, brain to client envelope) + Skyfall (MCP) + AURORA Device Bridge. Today the gap matrix marks it partial. Missing: one AURORA Device Bridge per computer, one authenticated brain per person, and a connected-client check.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: Freefall (MCP, brain to client envelope) + Skyfall (MCP) + AURORA Device Bridge

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server, plus the member's own device (macOS and phone parts not run here)

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Freefall MCP, 9 tools: observe, run_task, task_status, tasks, act, point, decide, stop, set_mode. Skyfall MCP over stdio, 9 tools: look, click, type, press, scroll, drag, open, screenshot, stop (table 1.1). Relay on the device: forwards only listed tools and one step line per gate decision; refuses freefall_run_task, point, decide, set_mode, and the point and task add lines inside freefall_act. Transport: loopback relay `ws://127.0.0.1` `/v1/session` for Freefall, stdio client of Skyfall --mcp

**Evidence** (from the gap matrix): `ev/pytest.txt`; `freefall/protocol/README.md:4`; `freefall/src/freefall/server/__init__.py:132`; `freefall/src/freefall/server/__init__.py:295`; `freefall/clients/protocol/src/lib.rs:15`; `ev/proof/chains.txt`; `ev/proof/deskagent.txt`; `freefall/src/freefall/cli.py:1722`; `ev/r5/toolcheck.txt`; `ev/r5/spike.txt`; `skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:145`; `skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:160`; `skyfall/swift/Sources/SkyfallSession/AgentLink.swift:217`; `freefall/src/freefall/mcp/__init__.py:146`; `freefall/src/freefall/mcp/__init__.py:119`; `freefall/src/freefall/server/__init__.py:148`; `freefall/src/freefall/server/__init__.py:206`; `freefall/protocol/freefall-protocol.v1.json:68`; `ev/r5/desk_probe.txt`; `freefall/src/freefall/mcp/__init__.py:145`; `freefall/src/freefall/mcp/__init__.py:230`; `skyfall/swift/Sources/SkyfallSession/AgentLink.swift:19`; `skyfall/swift/Sources/SkyfallSession/AgentLink.swift:89`; `ev/r5/desk.txt`; `skyfall/swift/Sources/SkyfallApp/main.swift:33`; `skyfall/swift/Sources/SkyfallSession/AgentRelay.swift:101`; `freefall/clients/core/src/transport.rs:54`

**Search record**: `bench/reuse/deskagent.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: Freefall (MCP, brain to client envelope) + Skyfall (MCP) + AURORA Device Bridge; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/deskagent/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/deskagent/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/deskagent/` and imports only the contracts named above.
