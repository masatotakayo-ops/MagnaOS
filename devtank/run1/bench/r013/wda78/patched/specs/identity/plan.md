# Implementation Plan: Sign-in: email with passkeys, Entra ID, Active Directory, Google; directory sync

**Branch**: `034-identity` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.keycloak`

## Summary

Sign-in is delivered by Keycloak + AURORA sign-in and role proxy. Today the gap matrix marks it partial. Missing: the proxy; app, preview, and Coder routes are not covered by it.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: Keycloak + AURORA sign-in and role proxy

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; only unclassified data goes to outside services, through the gate

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): OIDC to Keycloak; proxy set as the edge upstreams. Checked: Keycloak OpenID Connect (not cloned) (doc) `AgentVerse-OS/store/keycloak-coolify/manifest.yaml:6`; edge upstream env for the AURORA proxy (public) `AgentVerse-OS/cloudd/src/config.rs:135`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/config.rs:135`; `AgentVerse-OS/cloudd/src/config.rs:136`; `AgentVerse-OS/cloudd/src/api.rs:3`; `AgentVerse-OS/store/keycloak-coolify/manifest.yaml:33`; `AgentVerse-OS/store/keycloak-coolify/manifest.yaml:6`

**Search record**: `bench/reuse/identity.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: Keycloak + AURORA sign-in and role proxy; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: outside services are involved (Entra, Google). Only unclassified data goes to them, each send passes the gate, classified data never leaves the server, and air-gapped mode turns them off.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/identity/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/identity/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/identity/` and imports only the contracts named above.
