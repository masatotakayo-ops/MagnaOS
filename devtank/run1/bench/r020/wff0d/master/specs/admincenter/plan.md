# Implementation Plan: Admin center: people, roles, permissions, desktops, agents, devices, policies

**Branch**: `033-admincenter` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.keycloak`, `aurora_contracts.adapters.buzz`, `aurora_contracts.adapters.agentverse`

## Summary

Admin center is delivered by AURORA Admin center over Keycloak, Buzz, and AgentVerse. Today the gap matrix marks it missing. No manager field (org chart) and no seat licence.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA Admin center over Keycloak, Buzz, and AgentVerse

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Keycloak Admin REST for 10 of 13 pages (users, organisations, groups, roles, authorization services, identity providers, sessions, events); Buzz and AgentVerse for 5. Table: `ev/admin.tsv`

**Evidence** (from the gap matrix): `ev/admin.tsv`; `ev/keycloak-openapi.json:14248`; `ev/keycloak-openapi.json:8878`; `ev/keycloak-openapi.json:13136`; `ev/keycloak-openapi.json:4100`; `ev/keycloak-openapi.json:9795`; `ev/keycloak-openapi.json:8182`; `ev/keycloak-openapi.json:199`; `buzz/crates/buzz-relay/src/router.rs:595`; `AgentVerse-OS/cloudd/src/api.rs:133`; `AgentVerse-OS/agents/src/main.rs:161`; `bench/reuse/admincenter.json`

## Reuse-first decision

- **Candidate**: `hasinhayder/tyro-dashboard`
- **Licence**: MIT, read in `bench/reuse/repos/hasinhayder__tyro-dashboard/LICENSE`
- **Decision**: Rejected.
- **Reason** (from the gap matrix, not run here): no: a second user stack beside Keycloak.
- **Search record**: `bench/reuse/admincenter.json`
- **Permissive results not read**: 4: `mmtaee/ocserv-dashboard`, `zexahq/better-auth-starter`, `LandmineHQ/duckai-cpa`, `ZerosAndOnesLLC/rIDM`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AURORA Admin center over Keycloak, Buzz, and AgentVerse; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/admincenter/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/admincenter/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/admincenter/` and imports only the contracts named above.
