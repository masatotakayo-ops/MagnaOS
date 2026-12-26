# Implementation Plan: Files across projects

**Branch**: `012-files` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Summary

Files across projects is delivered by AgentVerse cloudd. Today the gap matrix marks it covered. The adopted interface exists; write only the glue.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse cloudd

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): `/api/files/{root}/list`, upload; project fs

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:274`; `AgentVerse-OS/cloudd/src/api.rs:277`; `AgentVerse-OS/cloudd/src/api.rs:185`; `AgentVerse-OS/cloudd/src/files.rs:130`; `AgentVerse-OS/cloudd/src/files.rs:103`; `AgentVerse-OS/cloudd/src/api.rs:988`; `AgentVerse-OS/cloudd/src/files.rs:126`; `AgentVerse-OS/cloudd/src/api.rs:1012`; `AgentVerse-OS/cloudd/src/files.rs:186`; `ev/proof/chains.txt`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse cloudd; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/files/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/files/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/files/` and imports only the contracts named above.
