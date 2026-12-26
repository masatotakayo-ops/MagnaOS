# Implementation Plan: Devices and the phone app

**Branch**: `042-devices` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.tauri`

## Summary

Devices and the phone app is delivered by AgentVerse PWA + Tauri + AURORA device service. Today the gap matrix marks it partial. Missing: Tauri shell, phone app packaging, and a device list.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse PWA + Tauri + AURORA device service

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server, plus the member's own device (macOS and phone parts not run here)

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Push subscribe; Tauri invoke_handler; AURORA service calls `AgentVerse-OS/agents/src/main.rs:161`. Checked: Tauri plugin API (public) `tauri/crates/tauri/src/app.rs:639`

**Evidence** (from the gap matrix): `AgentVerse-OS/agents/src/main.rs:161`; `tauri/crates/tauri/src/lib.rs:674`; `ev/slot_interfaces.txt`; `tauri/crates/tauri/src/app.rs:639`

**Search record**: `bench/reuse/devices.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse PWA + Tauri + AURORA device service; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/devices/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/devices/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/devices/` and imports only the contracts named above.
