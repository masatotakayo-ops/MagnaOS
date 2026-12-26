# Implementation Plan: Teams, Zoom, and Webex connectors

**Branch**: `037-integrations` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.permissions`

## Summary

Teams, Zoom, and Webex connectors is delivered by AURORA Teams, Zoom, and Webex connectors. Today the gap matrix marks it missing. No connector in any base component.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA Teams, Zoom, and Webex connectors

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Connector as MCP server; vendor APIs (not in any clone). Checked: no interface in any base source (grep teams\.microsoft\.com or graph\.microsoft\.com or api\.zoom\.us or webexapis\.com)

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:168`; `bench/reuse/integrations.json`

## Reuse-first decision

- **Candidate**: `Vexa-ai/vexa`
- **Licence**: Apache-2.0, read in `bench/reuse/repos/Vexa-ai__vexa/LICENSE`
- **Decision**: Not adopted. It fits part of the feature only, and adopting that part is still open.
- **Reason** (from the gap matrix, not run here): partial: meeting bots and transcripts for Teams and Zoom (and Meet); Webex only as a link keyword; no chat or mail.
- **Search record**: `bench/reuse/integrations.json`
- **Permissive results not read**: 6: `CopilotKit/OpenTag`, `microsoft/Agents`, `microsoft/teams-sdk`, `screenappai/meeting-bot`, `zoom/arlo`, `voximir-p/zoom-flooder-bot`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AURORA Teams, Zoom, and Webex connectors, pinned and adapted from outside.
- III One safety gate: every effect goes through `aurora_contracts.permissions` and the gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/integrations/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/integrations/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/integrations/` and imports only the contracts named above.
