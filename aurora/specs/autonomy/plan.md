# Implementation Plan: Earned autonomy: Propose, Act with review, Act and report

**Branch**: `027-autonomy` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.settings`, `aurora_contracts.gate`, `aurora_contracts.front`

## Summary

Earned autonomy is delivered by AURORA autonomy service. Today the gap matrix marks it missing. No trust levels in AgentVerse.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA autonomy service

**Storage**: AURORA's own records on the company's server, keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Answers session permission requests according to trust level; reads agent policy. Checked: GET,PUT `/api/agents/policy` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:184`; Buzz kind 30181 agent role grant (public) `buzz/crates/buzz-core/src/kind.rs:150`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:172`; `AgentVerse-OS/cloudd/src/api.rs:184`; `buzz/crates/buzz-core/src/kind.rs:150`; `bench/reuse/autonomy.json`

## Reuse-first decision

- **Candidate**: `openguardrails/openguardrails`
- **Licence**: Apache-2.0, read in `bench/reuse/repos/openguardrails__openguardrails/LICENSE`
- **Decision**: Not adopted. It fits part of the feature only, and adopting that part is still open.
- **Reason** (from the gap matrix, not run here): partial: allow, deny, one-time approval policy for agent tool calls; earned trust levels not seen in its README.
- **Search record**: `bench/reuse/autonomy.json`
- **Permissive results not read**: 7: `Govcraft/emergent`, `mwolff44/pi-secured-setup`, `NVIDIA/Nomos`, `MasuRii/pi-permission-system`, `Garrus800-stack/genesis-agent`, `AAI-Society/vsla`, `aashish254/agentvault`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: no adopted part is named for this feature. AURORA writes AURORA autonomy service only after the reuse-first search is judged.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/autonomy/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/autonomy/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/autonomy/` and imports only the contracts named above.
