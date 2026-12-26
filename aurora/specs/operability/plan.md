# Implementation Plan: Every app fully operable by asking AURORA and by voice

**Branch**: `053-operability` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`

## Summary

Every app fully operable by asking AURORA and by voice is delivered by AURORA kernel (operability and Ask). Today the gap matrix marks it missing. AgentVerse states it is not voice controlled.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA kernel (operability and Ask)

**Storage**: AURORA's own records on the company's server, keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Drives apps via MCP, NOCA workers, and the HTTP APIs behind the proxy. Checked: GET,POST `/api/projects/{name}/mcp` (registers an AURORA MCP server per project) (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:168`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:168`; `AgentVerse-OS/cloudd/src/api.rs:298`; `AgentVerse-OS/cloudd/src/config.rs:135`; `AgentVerse-OS/cloudd/src/config.rs:136`; `bench/reuse/operability.json`

## Reuse-first decision

- **Candidate**: `gonzaroman/acornix`
- **Licence**: MIT, read in `bench/reuse/repos/gonzaroman__acornix/LICENSE`
- **Decision**: Rejected.
- **Reason** (from the gap matrix, not run here): no: Android shortcuts app.
- **Search record**: `bench/reuse/operability.json`
- **Permissive results not read**: 5: `fdaneluzzi/voice-assist-improver`, `UnifiedOblivion/Vellum`, `sandraschi/resonite-mcp`, `watscho/chat-gpt-telegram-bot`, `nemesismr008/JARVIS-AI-Android`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: no adopted part is named for this feature. AURORA writes AURORA kernel (operability and Ask) only after the reuse-first search is judged.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/operability/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/operability/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/operability/` and imports only the contracts named above.
