# Implementation Plan: Earned autonomy: Propose, Act with review, Act and report

**Branch**: `027-autonomy` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.settings`

## Summary

Earned autonomy is delivered by AURORA autonomy service. Today the gap matrix marks it missing. No trust levels in AgentVerse.

**Reuse-first candidate**: `openguardrails/openguardrails`, licence Apache-2.0. Adopted in part: allow, deny, one-time approval policy for agent tool calls; earned trust levels not seen in its README.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA autonomy service

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Answers session permission requests according to trust level; reads agent policy. Checked: GET,PUT `/api/agents/policy` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:184`; Buzz kind 30181 agent role grant (public) `buzz/crates/buzz-core/src/kind.rs:150`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:172`; `AgentVerse-OS/cloudd/src/api.rs:184`; `buzz/crates/buzz-core/src/kind.rs:150`; `ev/reuse/autonomy.json`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AURORA autonomy service, pinned and adapted from outside.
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
