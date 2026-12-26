# Implementation Plan: Passwords and access: keys agents never see

**Branch**: `038-passwords` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`

## Summary

Passwords and access is delivered by AgentVerse vault + gate + AURORA. Today the gap matrix marks it partial. Missing: the same for every app credential; the reveal route returns app passwords and has no authorization without the proxy.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse vault + gate + AURORA

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Gate header insertion; app setting reveal and rotate. Checked: PUT internal secrets (service token, local only) (public) `AgentVerse-OS/cloudd/src/api.rs:61`; OpenShell CreateSecret (public) `OpenShell/proto/openshell.proto:498`

**Evidence** (from the gap matrix): `ev/gate_spike.txt`; `AgentVerse-OS/cloudd/src/gate.rs:38`; `AgentVerse-OS/cloudd/src/api.rs:248`; `AgentVerse-OS/cloudd/src/api.rs:249`; `AgentVerse-OS/cloudd/src/api.rs:61`; `OpenShell/proto/openshell.proto:498`

**Search record**: `bench/reuse/passwords.json` (cached; results not judged yet)

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse vault + gate + AURORA; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/passwords/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/passwords/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/passwords/` and imports only the contracts named above.
