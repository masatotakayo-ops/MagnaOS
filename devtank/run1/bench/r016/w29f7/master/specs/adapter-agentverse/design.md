# Implementation Plan: AgentVerse adapter

**Kind**: adapter | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: projects, files, terminal, vscode, engines, store

**Architecture**: "AURORA talks to AgentVerse only through cloudd"

## Summary

Projects, engines, routines, and store through cloudd's public API.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: gate, ledger

**Storage**: see Data

**Testing**: pytest; smoke test against the staging stack

**Target Platform**: Linux server; Docker staging on the owner's Mac and in the cloud through G5

**Project Type**: adapter outside the adopted parts

**Constraints**: no fork of an adopted core; data stays on the server; every effect passes the gate

**Scale/Scope**: one workspace

## Constitution Check

- Operable by asking: each built operation lists how a person asks for it.
- Adopt first: only the listed operations of the adopted part are called.
- One safety gate: effects pass the gate before the component sees them.
- Test first: the rows marked to write or confirm are written before the code.

## Interfaces

### Built (closed operation list, read from the class)

| Operation | Effect | Asked as | Required | Optional |
|---|---|---|---|---|
| list_projects | read | Show my projects | none | none |
| delete_project | delete | Delete project X | name | none |
| grant | access | Give project X storage | name, capability | app |
| read_file | read | Open this file | name, path | none |
| write_file | write | Save this file | name, path, content | none |
| prompt | write | Ask the engine in project X | name, session, content | none |
| answer_permission | access | Allow that tool | name, session, request_id, behavior | message |

### Built (functions and classes in the master)

- `aurora_contracts/adapters/agentverse.py:9` `hidden`(parts)
- `aurora_contracts/adapters/agentverse.py:15` `safe_path`(root, rel)
- `aurora_contracts/adapters/agentverse.py:29` `AgentVerse` methods: validate, build

## Data

None of its own; reads projects, grants, and files.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | cloudd has no authorization | deny-by-default front in front of it; network reaches it only through AURORA |
| 2 | Symlink escapes the project | safe_path |
| 3 | Published release lacks routes | build from the pinned commit |
| 4 | Terminal and VS Code streams | not in the closed list yet: to add, with the same gate |

## Cost

- Build: about 400 lines of new production code (estimate by judgment, not measured)
- Run: Needs Linux with KVM and Incus: not run here
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_adapters.py`; `tests/test_identity.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: cloudd has no authorization | deny-by-default front in front of it; network reaches it only through AURORA | to write or confirm |
| 2 | Inject: Symlink escapes the project | safe_path | to write or confirm |
| 3 | Inject: Published release lacks routes | build from the pinned commit | to write or confirm |
| 4 | Inject: Terminal and VS Code streams | not in the closed list yet: to add, with the same gate | to write or confirm |

## Stand-in

mock_cloudd in tests

## Project Structure

- `aurora_contracts/adapters/agentverse.py`

## Complexity Tracking

No constitution violation to justify.
