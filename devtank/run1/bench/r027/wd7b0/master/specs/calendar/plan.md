# Implementation Plan: Calendar sync and find a time across people and agents

**Branch**: `009-calendar` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Summary

Calendar sync and find a time across people and agents is delivered by AURORA Calendar service + Outlook and Google connectors. Today the gap matrix marks it missing. Store has a CalDAV server app only; no sync or find-a-time.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA Calendar service + Outlook and Google connectors

**Storage**: AURORA's own records on the company's server, keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; only unclassified data goes to outside services, through the gate

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Connector as MCP server; vendor calendar APIs (not in any clone). Checked: Baikal CalDAV server (store app) (app) `AgentVerse-OS/store/baikal/manifest.yaml:23`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:168`; `AgentVerse-OS/store/baikal/manifest.yaml:23`; `bench/reuse/calendar.json`

## Reuse-first decision

- **Candidate**: `natelindev/tsdav`
- **Licence**: MIT, read in `bench/reuse/repos/natelindev__tsdav/LICENSE`
- **Decision**: Not adopted. It fits part of the feature only, and adopting that part is still open.
- **Reason** (from the gap matrix, not run here): partial: CalDAV client library; no Outlook or find-a-time.
- **Search record**: `bench/reuse/calendar.json`
- **Permissive results not read**: 5: `bergercookie/syncall`, `smanookian/calinator`, `DouglasdeMoura/chroncal`, `eigen-is/eigen`, `promaaa/sync-calendar-omarchy`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: no adopted part is named for this feature. AURORA writes AURORA Calendar service + Outlook and Google connectors only after the reuse-first search is judged.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: outside services are involved (Google, Outlook). Only unclassified data goes to them, each send passes the gate, classified data never leaves the server, and air-gapped mode turns them off.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/calendar/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/calendar/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/calendar/` and imports only the contracts named above.
