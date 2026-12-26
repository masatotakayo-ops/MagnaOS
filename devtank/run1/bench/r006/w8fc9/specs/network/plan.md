# Implementation Plan: Private network: Tailscale, Headscale when air-gapped

**Branch**: `043-network` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.settings`, `aurora_contracts.permissions`

## Summary

Private network is delivered by Tailscale + Headscale + AURORA network service. Today the gap matrix marks it partial. Missing: Headscale (BSD-3-Clause, not cloned) and the air-gapped login server setting.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: Tailscale + Headscale + AURORA network service

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Installer and `/api/setup/tailscale/login`; AURORA service calls `AgentVerse-OS/cloudd/src/api.rs:284`. Checked: POST `/api/setup/tailscale/login` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:284`

**Evidence** (from the gap matrix): `AgentVerse-OS/bootstrap/host/install-host.sh:72`; `AgentVerse-OS/cloudd/src/api.rs:284`; `ev/slot_interfaces.txt`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: Tailscale + Headscale + AURORA network service, pinned and adapted from outside.
- III One safety gate: every effect goes through `aurora_contracts.permissions` and the gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/network/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/network/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/network/` and imports only the contracts named above.
