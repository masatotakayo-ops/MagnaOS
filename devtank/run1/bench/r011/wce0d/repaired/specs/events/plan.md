# Implementation Plan: Event contract: sounds and visuals for every engine event

**Branch**: `050-events` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.events`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`

## Summary

Event contract is delivered by AURORA interface. Today the gap matrix marks it missing. The desktop plays no sounds.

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

**Interface used** (from the gap matrix): Subscribes to GET `/api/events`. Checked: no interface in any base source (grep new Audio\( or AudioContext)

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:372`; `bench/reuse/events.json`

## Reuse-first decision

- **Candidate**: `mohak34/opencode-notifier`
- **Licence**: MIT, read in `bench/reuse/repos/mohak34__opencode-notifier/LICENSE`
- **Decision**: Rejected.
- **Reason** (from the gap matrix, not run here): no: plugin for another tool.
- **Search record**: `bench/reuse/events.json`
- **Permissive results not read**: 5: `wyattjoh/claude-code-notification`, `Melinda-Mel/qq-chime-skill`, `Laplace-bit/dsh-bell-notify`, `Ninju153311/soundcloud-api-ts-next`, `RonitSachdev/ccnudge`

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
specs/events/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/events/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/events/` and imports only the contracts named above.
