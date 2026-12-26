# Implementation Plan: Workspace named after the company, renamable live

**Branch**: `045-workspace` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.settings`, `aurora_contracts.events`, `aurora_contracts.gate`, `aurora_contracts.front`

## Summary

Workspace named after the company, renamable live is delivered by AURORA workspace service. Today the gap matrix marks it missing. In AgentVerse 'workspace' means a project container, not the company.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA workspace service

**Storage**: AURORA's own records on the company's server, keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Own store, served behind the same proxy upstreams. Checked: OpenShell CreateWorkspace (sandbox scope only) (public) `OpenShell/proto/openshell.proto:919`; Buzz `/operator/communities` (one per company) (public) `buzz/crates/buzz-relay/src/router.rs:535`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/config.rs:135`; `AgentVerse-OS/cloudd/src/config.rs:136`; `OpenShell/proto/openshell.proto:919`; `buzz/crates/buzz-relay/src/router.rs:535`; `bench/reuse/workspace.json`

## Reuse-first decision

- **Candidate**: `egret-data/platform`
- **Licence**: Apache-2.0, read in `bench/reuse/repos/egret-data__platform/LICENSE`
- **Decision**: Rejected.
- **Reason** (from the gap matrix, not run here): no: a multi-tenant data platform.
- **Search record**: `bench/reuse/workspace.json`
- **Permissive results not read**: 5: `Huskyauto/VisionClaw-Agent-Public-Release`, `SimplerDevelopment/SimplerDevelopment`, `sireto/custom-domain`, `Simbaorz/zhizhi`, `mikeshu2001/newsparser-public`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: no adopted part is named for this feature. AURORA writes AURORA workspace service only after the reuse-first search is judged.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/workspace/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/workspace/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/workspace/` and imports only the contracts named above.
