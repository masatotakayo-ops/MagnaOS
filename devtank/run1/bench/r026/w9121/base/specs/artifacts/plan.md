# Implementation Plan: Artifacts: documents, sheets, decks, apps, code, media with versions

**Branch**: `004-artifacts` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.buzz`

## Summary

Artifacts is delivered by AURORA Artifacts service + adopted editors. Today the gap matrix marks it missing. No versioned artifact model.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA Artifacts service + adopted editors

**Storage**: AURORA's own records on the company's server, keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): PUT project file; Store install for editors. Checked: Buzz kind 45010 artifact (public) `buzz/crates/buzz-core/src/kind.rs:697`; GET `/api/files/{root}/read` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:275`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:186`; `AgentVerse-OS/cloudd/src/api.rs:242`; `buzz/crates/buzz-core/src/kind.rs:697`; `AgentVerse-OS/cloudd/src/api.rs:275`; `bench/reuse/artifacts.json`

## Reuse-first decision

- **Candidate**: `ether/etherpad`
- **Licence**: Apache-2.0, read in `bench/reuse/repos/ether__etherpad/LICENSE`
- **Decision**: Not adopted. It fits part of the feature only, and adopting that part is still open.
- **Reason** (from the gap matrix, not run here): partial: versioned text documents only, no sheets, decks, or media.
- **Search record**: `bench/reuse/artifacts.json`
- **Permissive results not read**: 3: `suitenumerique/docs`, `nyblnet/bento`, `docs-plus/docs.plus`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: no adopted part is named for this feature. AURORA writes AURORA Artifacts service + adopted editors only after the reuse-first search is judged.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/artifacts/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/artifacts/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/artifacts/` and imports only the contracts named above.
