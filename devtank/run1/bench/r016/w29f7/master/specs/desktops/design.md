# Implementation Plan: Workspace and desktops

**Kind**: service | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: workspace, desktops, projects, personal

**Architecture**: "Desktops (Plant, Finance, Personal)"

## Summary

One workspace named after the company, divided into desktops.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: agentverse, settings, identity

**Storage**: see Data

**Testing**: pytest; smoke test against the staging stack

**Target Platform**: Linux server; Docker staging on the owner's Mac and in the cloud through G5

**Project Type**: service outside the adopted parts

**Constraints**: no fork of an adopted core; data stays on the server; every effect passes the gate

**Scale/Scope**: one workspace

## Constitution Check

- Operable by asking: each proposed interface needs an Ask phrase before release (to write).
- Adopt first: no adopted part provides this whole service.
- One safety gate: effects pass the gate before the component sees them.
- Test first: the rows marked to write or confirm are written before the code.

## Interfaces

### Built (functions and classes in the master)

- `aurora_contracts/permissions.py:20` `Refused`
- `aurora_contracts/permissions.py:24` `Principal`
- `aurora_contracts/permissions.py:37` `Place`
- `aurora_contracts/permissions.py:44` `label`(text)
- `aurora_contracts/permissions.py:52` `rank`(c)
- `aurora_contracts/permissions.py:55` `covers`(target, source)
- `aurora_contracts/permissions.py:60` `cleared`(p, data_class)
- `aurora_contracts/permissions.py:71` `classify_output`(sources)
- `aurora_contracts/permissions.py:80` `signed_in`(p, now)
- `aurora_contracts/permissions.py:95` `delegated`(p, desktop)
- `aurora_contracts/permissions.py:99` `check`(p, effect, desktop, data_class, target_class, now)
- `aurora_contracts/permissions.py:124` `enter`(p, desktop, place)
- `aurora_contracts/permissions.py:134` `may_approve`(approver, requester_id, effect, desktop)

### To build (proposed, not written yet)

- GET /workspace
- PUT /workspace/name
- POST /desktops from a template
- GET /desktops/{id}/projects (AgentVerse projects)

## Data

Workspace name and domain (one setting); desktop records with apps, agents, groups, and windows; project to desktop mapping.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Project belongs to no desktop | hidden from everyone but the owner |
| 2 | Rename while links exist | addresses follow one setting; old links expire |
| 3 | Member of one desktop reads another | permission check denies by default |
| 4 | AgentVerse unreachable | desktop list shows, project actions fail with the reason |

## Cost

- Build: about 600 lines of new production code (estimate by judgment, not measured)
- Run: Part of the aurora process; an AgentVerse container per project
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_adapters.py`; `tests/test_ask.py`; `tests/test_budget.py`; `tests/test_conformance.py`; `tests/test_front.py`; `tests/test_hands.py`; `tests/test_identity.py`; `tests/test_job.py`; `tests/test_permissions.py`; `tests/test_r13.py`; `tests/test_r14.py`; `tests/test_settings.py`; `tests/test_slice.py`; `tests/test_slice_carried.py`; `tests/test_worker_answer.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Project belongs to no desktop | hidden from everyone but the owner | to write or confirm |
| 2 | Inject: Rename while links exist | addresses follow one setting; old links expire | to write or confirm |
| 3 | Inject: Member of one desktop reads another | permission check denies by default | to write or confirm |
| 4 | Inject: AgentVerse unreachable | desktop list shows, project actions fail with the reason | to write or confirm |


## Project Structure

- `aurora_contracts/permissions.py`

## Complexity Tracking

No constitution violation to justify.
