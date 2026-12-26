# Implementation Plan: Settings service

**Kind**: service | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: settings, languages, scapes, widgets

**Architecture**: "One Settings app"

## Summary

Every setting in one place, changed by clicking or asking.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: ledger, keycloak, agentverse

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

- `aurora_contracts/settings.py:27` `check_value`(key, value)
- `aurora_contracts/settings.py:43` `Settings` methods: dump, load, find, schema, get, set, reset, lock, unlock, admit, undoable, undo
- `aurora_contracts/data/settings.json` (data file)

### To build (proposed, not written yet)

- GET /settings?q=
- PUT /settings/{key}
- POST /settings/{key}/lock
- POST /settings/undo/{n}

## Data

Key, scope, type, default, who may change, lock; values held by an adopted part are read from it and never copied.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Owning part rejects the write | nothing recorded as changed; error shown |
| 2 | Part changed behind our back | value is read through, so the screen shows the truth |
| 3 | Admin lock then a user write | refused; locked value wins |
| 4 | Undo after a later change | undoable refuses it |

## Cost

- Build: about 600 lines of new production code (estimate by judgment, not measured)
- Run: Part of the aurora process
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_ask.py`; `tests/test_settings.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Owning part rejects the write | nothing recorded as changed; error shown | to write or confirm |
| 2 | Inject: Part changed behind our back | value is read through, so the screen shows the truth | to write or confirm |
| 3 | Inject: Admin lock then a user write | refused; locked value wins | to write or confirm |
| 4 | Inject: Undo after a later change | undoable refuses it | to write or confirm |


## Project Structure

- `aurora_contracts/settings.py`
- `aurora_contracts/data/settings.json`

## Complexity Tracking

No constitution violation to justify.
