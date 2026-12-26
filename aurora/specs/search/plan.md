# Implementation Plan: One search over messages, meetings, files, artifacts, people, and jobs

**Branch**: `054-search` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.buzz`, `aurora_contracts.adapters.agentverse`

## Summary

One search over messages, meetings, files, artifacts, people, and jobs is delivered by Buzz search + AgentVerse session search + AURORA. Today the gap matrix marks it partial. Missing: one index over meetings, files, artifacts, people, and jobs with clearance filtering.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: Buzz search + AgentVerse session search + AURORA

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): buzz-search; GET project search and `/agents/api/search`. Checked: GET `/api/projects/{name}/search` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:167`; GET `/agents/api/search` (public, behind proxy) `AgentVerse-OS/agents/src/main.rs:152`

**Evidence** (from the gap matrix): `buzz/crates/buzz-search/src/lib.rs:175`; `AgentVerse-OS/cloudd/src/api.rs:167`; `AgentVerse-OS/agents/src/main.rs:152`

**Search record**: `bench/reuse/search.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: Buzz search + AgentVerse session search + AURORA; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/search/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/search/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/search/` and imports only the contracts named above.
