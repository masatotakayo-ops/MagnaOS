# Implementation Plan: Activity: now, live, scheduled, done, improved

**Branch**: `010-activity` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.noca`

## Summary

Activity is delivered by AgentVerse events + AURORA Activity view. Today the gap matrix marks it partial. Missing: one view of now, live, scheduled, done, improved.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse events + AURORA Activity view

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): GET `/api/events`; GET `/agents/api/runs`. Checked: GET `/api/events` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:132`; GET `/agents/api/runs` (public, behind proxy) `AgentVerse-OS/agents/src/main.rs:134`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:372`; `AgentVerse-OS/agents/src/main.rs:134`; `AgentVerse-OS/cloudd/src/api.rs:132`

**Search record**: `bench/reuse/activity.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse events + AURORA Activity view; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/activity/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/activity/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/activity/` and imports only the contracts named above.
