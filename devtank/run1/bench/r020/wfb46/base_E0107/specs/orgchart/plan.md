# Implementation Plan: Org chart from the directory

**Branch**: `036-orgchart` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.keycloak`

## Summary

Org chart from the directory is delivered by AURORA org chart over the Keycloak Admin API. Today the gap matrix marks it missing. No chart is drawn by any component.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA org chart over the Keycloak Admin API

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Keycloak Admin REST `/admin/realms/{realm}/groups` and users (documentation). Checked: Keycloak Admin REST groups (not cloned) (doc) `AgentVerse-OS/store/keycloak-coolify/manifest.yaml:6`

**Evidence** (from the gap matrix): `ev/keycloak_rest.txt`; `AgentVerse-OS/store/keycloak-coolify/manifest.yaml:6`; `bench/reuse/orgchart.json`

## Reuse-first decision

- **Candidate**: `whackyhack/Splunk-org-chart`
- **Licence**: Apache-2.0, read in `bench/reuse/repos/whackyhack__Splunk-org-chart/LICENSE`
- **Decision**: Rejected.
- **Reason** (from the gap matrix, not run here): no: a Splunk dashboard demo.
- **Search record**: `bench/reuse/orgchart.json`
- **Permissive results not read**: 0

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AURORA org chart over the Keycloak Admin API; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/orgchart/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/orgchart/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/orgchart/` and imports only the contracts named above.
