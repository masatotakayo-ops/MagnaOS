# Implementation Plan: 11 Scapes and HUMAIN Signature theme, Pro mode

**Branch**: `049-scapes` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.settings`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.tauri`

## Summary

11 Scapes and HUMAIN Signature theme, Pro mode is delivered by AURORA interface. Today the gap matrix marks it missing. The 11 Scapes and the Signature theme do not exist.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA interface

**Storage**: AURORA's own records on the company's server, keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Own theme; stored through `/api/settings/desktop`. Checked: wallpaper list compiled into theme.ts (internal) `AgentVerse-OS/desktop/src/lib/theme.ts:56`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:281`; `AgentVerse-OS/desktop/src/lib/theme.ts:56`; `bench/reuse/scapes.json`

## Reuse-first decision

- **Candidate**: `programmersd21/wallr`
- **Licence**: MIT, read in `bench/reuse/repos/programmersd21__wallr/LICENSE`
- **Decision**: Rejected.
- **Reason** (from the gap matrix, not run here): no: Wayland wallpaper daemon, not usable in the web or Tauri client.
- **Search record**: `bench/reuse/scapes.json`
- **Permissive results not read**: 4: `championkazekagemold/wallpaper-engine-free`, `isshiki-works/wallpaper-engine-baker`, `WallpaperEngineLover/we_manager`, `NOOB-3301/LiveWallpaper`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: no adopted part is named for this feature. AURORA writes AURORA interface only after the reuse-first search is judged.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/scapes/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/scapes/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/scapes/` and imports only the contracts named above.
