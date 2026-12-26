# Implementation Plan: One Settings app: scopes, locks, search, history and undo, by asking

**Branch**: `031-settings` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.settings`, `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.keycloak`

## Summary

One Settings app is delivered by AURORA settings service over Keycloak and AgentVerse. Today the gap matrix marks it missing. Keycloak (documentation, not run): users, credentials, identity providers, realm policy. AgentVerse: two whole-server documents, backups, update channel, app environment settings; no scopes, locks, history, or undo. AURORA writes the store for 71 settings, the scope and lock rules, search, history, undo, and every write-through. 25 mockup source labels name an adopted component that does not hold the setting (10 AgentVerse, 6 LiveKit, 5 Tauri).

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA settings service over Keycloak and AgentVerse

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Of 92 mockup settings, 8 are held today (Keycloak 5: name, email, passkey, passkeys for all, sign-in provider; AgentVerse 3: update channel, backup schedule, snapshots kept), 13 partly, 71 by nothing adopted. Table: `ev/split.tsv`

**Evidence** (from the gap matrix): `ev/split.tsv`; `AgentVerse-OS/cloudd/src/api.rs:281`; `AgentVerse-OS/cloudd/src/api.rs:260`; `AgentVerse-OS/cloudd/src/api.rs:289`; `AgentVerse-OS/agents/src/main.rs:117`; `AgentVerse-OS/cloudd/src/api.rs:247`; `ev/keycloak-openapi.json:14698`; `ev/keycloak-openapi.json:9795`; `bench/reuse/settings.json`

## Reuse-first decision

- **Candidate**: `Flagsmith/flagsmith`
- **Licence**: BSD-3-Clause, read in `bench/reuse/repos/Flagsmith__flagsmith/LICENSE.md`
- **Decision**: Rejected.
- **Reason** (from the gap matrix, not run here): no for the whole feature.
- **Search record**: `bench/reuse/settings.json`
- **Permissive results not read**: 6: `thomaspoignant/go-feature-flag`, `featbit/featbit`, `Ryware/nona-config`, `basb7/flagward`, `PranshulSoni/FlowWatch`, `luonianxin/dsh-mcp-studio`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AURORA settings service over Keycloak and AgentVerse; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/settings/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/settings/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/settings/` and imports only the contracts named above.
