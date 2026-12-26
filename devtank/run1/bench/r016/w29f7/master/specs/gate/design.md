# Implementation Plan: Safety gate

**Kind**: service | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: safety, gate

**Architecture**: "The safety gate"

## Summary

One check before every effect.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: identity, nemo, hover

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

- `aurora_contracts/gate.py:8` `Held`
- `aurora_contracts/gate.py:13` `digest`(op, args)
- `aurora_contracts/gate.py:16` `Gate` methods: verdict, pass_through, approve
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
- `aurora_contracts/front.py:12` `front_call`(adapter, token, verify, op, desktop, args)
- `aurora_contracts/front.py:16` `http_transport`(base_url, timeout)
- `aurora_slice/egress.py:14` `local`(host)
- `aurora_slice/egress.py:48` `fence`(on, refused)

### To build (proposed, not written yet)

- pass_through(principal, op, args, effect, desktop) -> allow, or raise Held or Refused
- POST /gate/check for desktop agents
- policy rules: PUT /policies

## Data

Policy rules, clearances, single-use approvals keyed by the digest of op and args.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Gate process down | callers cannot act: adapters call the gate in process |
| 2 | Screening model errors | NeMo adapter counts only True as pass |
| 3 | Hover misses a risk (9 of 32 caught alone) | Hover may only make the verdict stricter |
| 4 | Component exposes an API without authorization | network policy: only the front reaches it |

## Cost

- Build: about 800 lines of new production code (estimate by judgment, not measured)
- Run: In process; no extra memory measured
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_adapters.py`; `tests/test_ask.py`; `tests/test_budget.py`; `tests/test_conformance.py`; `tests/test_front.py`; `tests/test_hands.py`; `tests/test_identity.py`; `tests/test_job.py`; `tests/test_permissions.py`; `tests/test_r13.py`; `tests/test_r14.py`; `tests/test_settings.py`; `tests/test_slice.py`; `tests/test_slice_carried.py`; `tests/test_worker_answer.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Gate process down | callers cannot act: adapters call the gate in process | to write or confirm |
| 2 | Inject: Screening model errors | NeMo adapter counts only True as pass | to write or confirm |
| 3 | Inject: Hover misses a risk (9 of 32 caught alone) | Hover may only make the verdict stricter | to write or confirm |
| 4 | Inject: Component exposes an API without authorization | network policy: only the front reaches it | to write or confirm |


## Project Structure

- `aurora_contracts/gate.py`
- `aurora_contracts/permissions.py`
- `aurora_contracts/front.py`
- `aurora_slice/egress.py`

## Complexity Tracking

No constitution violation to justify.
