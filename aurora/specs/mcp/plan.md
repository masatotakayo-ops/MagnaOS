# Implementation Plan: MCP servers and skills

**Branch**: `016-mcp` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.permissions`, `aurora_contracts.job`, `aurora_contracts.gate`, `aurora_contracts.front`, `aurora_contracts.adapters.agentverse`, `aurora_contracts.adapters.freefall`, `aurora_contracts.adapters.skyfall`

## Summary

MCP servers and skills is delivered by AgentVerse agentd + agents skills. Today the gap matrix marks it covered. The adopted interface exists; write only the glue.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AgentVerse agentd + agents skills

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): GET and POST project mcp; GET and POST `/agents/api/skills`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:168`; `AgentVerse-OS/agents/src/main.rs:124`; `AgentVerse-OS/agentd/src/mcp.rs:1`; `AgentVerse-OS/cloudd/src/api.rs:711`; `AgentVerse-OS/agentd/src/main.rs:128`; `AgentVerse-OS/agentd/src/main.rs:756`; `AgentVerse-OS/agentd/src/mcp.rs:107`; `AgentVerse-OS/agents/src/skills.rs:141`; `ev/proof/chains.txt`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AgentVerse agentd + agents skills; adopted parts are pinned and adapted from outside.
- III One safety gate: every effect goes through the permission model and the one gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/mcp/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/mcp/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/mcp/` and imports only the contracts named above.
