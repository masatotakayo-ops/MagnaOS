# Implementation Plan: Languages: English, Arabic right to left, Russian, Ukrainian, Spanish

**Branch**: `052-languages` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.tauri`, `aurora_contracts.adapters.agentverse`

## Summary

Languages is delivered by AgentVerse i18n + AURORA. Today the gap matrix marks it partial. Missing: Arabic and right to left layout.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse i18n + AURORA

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Dictionary definitions in the desktop. Checked: closed language union in define.ts (internal) `AgentVerse-OS/desktop/src/lib/i18n/define.ts:4`

**Evidence** (from the gap matrix): `AgentVerse-OS/desktop/src/lib/i18n/define.ts:4`

**Search record**: `bench/reuse/languages.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse i18n + AURORA; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/languages/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/languages/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/languages/` and imports only the contracts named above.
