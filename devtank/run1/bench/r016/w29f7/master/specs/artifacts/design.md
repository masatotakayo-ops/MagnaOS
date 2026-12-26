# Implementation Plan: Artifacts and classification

**Kind**: service | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: artifacts, files

**Architecture**: "Classification follows data"

## Summary

Every piece of work, versioned, with its origin and class.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: agentverse, gate, ledger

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
- `aurora_contracts/adapters/agentverse.py:9` `hidden`(parts)
- `aurora_contracts/adapters/agentverse.py:15` `safe_path`(root, rel)
- `aurora_contracts/adapters/agentverse.py:29` `AgentVerse` methods: validate, build

### To build (proposed, not written yet)

- GET /artifacts?q=
- POST /artifacts/{id}/versions
- POST /artifacts/{id}/share
- GET /artifacts/{id}/lineage

## Data

Artifact record with project, git commit, storage key, class (highest of its sources), sharing.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Dangling symlink writes outside the project | safe_path refuses it |
| 2 | Summary of confidential text written to an open group | classify_output keeps the highest class |
| 3 | External share without policy | refused; off by default |
| 4 | Large file upload stops half way | commit the record only after storage confirms |

## Cost

- Build: about 900 lines of new production code (estimate by judgment, not measured)
- Run: Disk per project
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_adapters.py`; `tests/test_ask.py`; `tests/test_budget.py`; `tests/test_conformance.py`; `tests/test_front.py`; `tests/test_hands.py`; `tests/test_identity.py`; `tests/test_job.py`; `tests/test_permissions.py`; `tests/test_r13.py`; `tests/test_r14.py`; `tests/test_settings.py`; `tests/test_slice.py`; `tests/test_slice_carried.py`; `tests/test_worker_answer.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Dangling symlink writes outside the project | safe_path refuses it | to write or confirm |
| 2 | Inject: Summary of confidential text written to an open group | classify_output keeps the highest class | to write or confirm |
| 3 | Inject: External share without policy | refused; off by default | to write or confirm |
| 4 | Inject: Large file upload stops half way | commit the record only after storage confirms | to write or confirm |


## Project Structure

- `aurora_contracts/permissions.py`
- `aurora_contracts/adapters/agentverse.py`

## Complexity Tracking

No constitution violation to justify.
