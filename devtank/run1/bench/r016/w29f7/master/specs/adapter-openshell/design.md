# Implementation Plan: OpenShell adapter

**Kind**: adapter | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: workers, gate

**Architecture**: "NVIDIA NOCA agent and OpenShell sandboxes"

## Summary

Sandboxes over the published gRPC service.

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
| create | write | Start a sandbox | name | none |
| list | read | Show sandboxes | none | none |
| exec | outside_write | Run this in the sandbox | name, command | none |
| stop | write | Stop the sandbox | name | none |
| delete | delete | Delete the sandbox | name | none |

### Built (functions and classes in the master)

- `aurora_contracts/adapters/openshell.py:4` `OpenShell` methods: build

## Data

Sandbox name to job id.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Egress not denied by default | set an explicit deny policy; not yet proven |
| 2 | Sandbox left running | stop on job end and on restart |
| 3 | Gateway down | worker jobs wait |
| 4 | Exec output huge | cap and truncate |

## Cost

- Build: about 150 lines of new production code (estimate by judgment, not measured)
- Run: Container per sandbox: not run here
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Egress not denied by default | set an explicit deny policy; not yet proven | to write or confirm |
| 2 | Inject: Sandbox left running | stop on job end and on restart | to write or confirm |
| 3 | Inject: Gateway down | worker jobs wait | to write or confirm |
| 4 | Inject: Exec output huge | cap and truncate | to write or confirm |

## Stand-in

none; calls are not made in the slice

## Project Structure

- `aurora_contracts/adapters/openshell.py`

## Complexity Tracking

No constitution violation to justify.
