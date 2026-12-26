# Implementation Plan: Local models by default; cloud only for unclassified work, labelled, per desktop

**Branch**: `055-models` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.settings`, `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Summary

Local models by default; cloud only for unclassified work, labelled, per desktop is delivered by AgentVerse LLM gate + local model apps + AURORA model policy. Today the gap matrix marks it partial. Missing: classification rule, cloud labelling, per-desktop policy, NIM.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse LLM gate + local model apps + AURORA model policy

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; only unclassified data goes to outside services, through the gate

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): `/api/llm/routes`, chat. Checked: POST `/api/llm/routes/{id}/chat` (public, behind proxy) `AgentVerse-OS/cloudd/src/api.rs:198`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:196`; `AgentVerse-OS/cloudd/src/api.rs:198`; `AgentVerse-OS/store/ollama-cpu/manifest.yaml:23`

**Search record**: `bench/reuse/models.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse LLM gate + local model apps + AURORA model policy; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: outside services are involved (cloud only). Only unclassified data goes to them, each send passes the gate, classified data never leaves the server, and air-gapped mode turns them off.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/models/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/models/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/models/` and imports only the contracts named above.
