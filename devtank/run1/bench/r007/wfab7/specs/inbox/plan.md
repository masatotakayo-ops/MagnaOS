# Implementation Plan: Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz)

**Branch**: `002-inbox` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Contracts**: `aurora_contracts.job`, `aurora_contracts.events`, `aurora_contracts.permissions`, `aurora_contracts.adapters.buzz`, `aurora_contracts.adapters.agentverse`

## Summary

Unified inbox sorted by an agent (Outlook, Gmail, Teams, Zoom, Webex, Buzz) is delivered by AURORA Inbox service + mail and chat connectors. Today the gap matrix marks it missing. No Outlook, Gmail, Teams, Zoom, or Webex client.

## Technical Context

**Language/Version**: Python 3 for contracts; adopted parts keep their own language

**Primary Dependencies**: AURORA Inbox service + mail and chat connectors

**Storage**: The store of the adopted part; AURORA records keyed by the job model

**Testing**: pytest against the contracts named above

**Target Platform**: The company's Linux server

**Project Type**: AURORA service or glue outside the adopted part

**Performance Goals**: No number is set by the owner or the specification

**Constraints**: Adopted parts are not forked; data stays on the server

**Scale/Scope**: One workspace

**Interface used** (from the gap matrix): Connectors register as MCP servers; Buzz `/query` for Buzz messages; vendor mail APIs (not in any clone). Checked: GET `/agents/api/inbox` (agent notices only) (public, behind proxy) `AgentVerse-OS/agents/src/main.rs:114`; Buzz POST `/query` (messages) (public) `buzz/crates/buzz-relay/src/router.rs:519`; Stalwart mail server (IMAP, JMAP) (app) `AgentVerse-OS/store/stalwart-mail/manifest.yaml:24`

**Evidence** (from the gap matrix): `AgentVerse-OS/cloudd/src/api.rs:168`; `buzz/crates/buzz-relay/src/router.rs:519`; `AgentVerse-OS/agents/src/main.rs:114`; `AgentVerse-OS/store/stalwart-mail/manifest.yaml:24`; `bench/reuse/inbox.json`

## Reuse-first decision

- **Candidate**: `leeguooooo/mail-use`
- **Licence**: MIT, read in `bench/reuse/repos/leeguooooo__mail-use/LICENSE`
- **Decision**: Not adopted. It fits part of the feature only, and adopting that part is still open.
- **Reason** (from the gap matrix, not run here): partial: IMAP and Gmail read, triage, send by CLI and MCP; mail only, no Teams, Zoom, Webex, or Buzz merge.
- **Search record**: `bench/reuse/inbox.json`
- **Permissive results not read**: 6: `fazlerocks/jevmail`, `Rajat25022005/Intelligent-Mail-Assistant`, `Ha22yX/auto-email-system`, `AgriciDaniel/claude-email`, `Airmail/airmail-mcp`, `U-C4N/Thunderbird-MCP`

## Constitution Check

- I Operable by asking: User Story 2 and FR for asking.
- II Adopt first: AURORA Inbox service + mail and chat connectors, pinned and adapted from outside.
- III One safety gate: every effect goes through `aurora_contracts.permissions` and the gate.
- IV Test first: tasks write the contract test before the code.
- V Sovereign by default: no data leaves the server.
- VI Licences: no copyleft part is bundled.

## Project Structure

### Documentation (this feature)

```text
specs/inbox/
  spec.md
  plan.md
  tasks.md
```

### Source Code (repository root)

```text
aurora/
  aurora_contracts/
  services/inbox/
  tests/contract/
```

**Structure Decision**: Glue for this feature lives in `aurora/services/inbox/` and imports only the contracts named above.
