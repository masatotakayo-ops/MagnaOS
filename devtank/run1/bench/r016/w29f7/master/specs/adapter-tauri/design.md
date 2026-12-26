# Implementation Plan: Tauri adapter

**Kind**: adapter | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: widgets, devices

**Architecture**: "packaged in Tauri"

## Summary

The desktop shell with a small command list.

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
| title | write | Rename this window | label, value | none |
| show | write | Show the window | label | none |
| hide | write | Hide the window | label | none |
| focus | write | Bring the window forward | label | none |
| emit | write | Tell the app something happened | event, payload | none |

### Built (functions and classes in the master)

- `aurora_contracts/adapters/tauri.py:4` `Tauri` methods: capability, build

## Data

None.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Webview asks for shell or files | capability not granted |
| 2 | Remote content injected | content security policy (Mac finding) |
| 3 | Offline fonts missing | bundle them (Mac finding) |
| 4 | Old app, new server | version check on connect |

## Cost

- Build: about 300 lines of new production code (estimate by judgment, not measured)
- Run: Desktop binary; built on the owner's Mac
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Webview asks for shell or files | capability not granted | to write or confirm |
| 2 | Inject: Remote content injected | content security policy (Mac finding) | to write or confirm |
| 3 | Inject: Offline fonts missing | bundle them (Mac finding) | to write or confirm |
| 4 | Inject: Old app, new server | version check on connect | to write or confirm |

## Stand-in

the browser

## Project Structure

- `aurora_contracts/adapters/tauri.py`

## Complexity Tracking

No constitution violation to justify.
