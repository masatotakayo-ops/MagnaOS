# Implementation Plan: Interface matches Design Master v1 screen by screen

**Branch**: `051-fidelity` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.events`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.tauri`

## Summary

Interface matches Design Master v1 screen by screen is delivered by AURORA interface (own Svelte app on Tauri). Today the gap matrix marks it missing. Restyling the AgentVerse desktop in place would fork it; a separate client over the APIs does not. That client is large work.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA interface (own Svelte app on Tauri)

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server, plus the member's own device (macOS and phone parts not run here)

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Own client over cloudd and agents HTTP APIs. Checked: desktop UI is compiled into cloudd (internal) `AgentVerse-OS/cloudd/src/api.rs:17`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:298`; `AgentVerse-OS/agents/src/main.rs:177`; `AgentVerse-OS/cloudd/src/api.rs:17`; `bench/reuse/fidelity.json`

## Reuse-first decision

- **Candidate**: `americanexpress/jest-image-snapshot`
- **Licence**: Apache-2.0, read in `bench/reuse/repos/americanexpress__jest-image-snapshot/LICENSE.txt`
- **Decision**: Not adopted. It is a test aid only, and adopting it for tests is still open.
- **Reason** (from the gap matrix, not run here): test aid only: compares screenshots with the mockup; builds no interface.
- **Search record**: `bench/reuse/fidelity.json`
- **Permissive results not read**: 7: `reg-viz/reg-suit`, `cypress-visual-regression/cypress-visual-regression`, `oblador/loki`, `reg-viz/reg-cli`, `Visual-Regression-Tracker/Visual-Regression-Tracker`, `samihalawa/visual-ui-debug-agent-mcp`, `snap-diff/snap_diff-capybara`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AURORA interface (own Svelte app on Tauri); adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/fidelity/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/fidelity/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/fidelity/` and imports only the contracts named above.
