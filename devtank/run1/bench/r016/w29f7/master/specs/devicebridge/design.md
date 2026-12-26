# Implementation Plan: Desktop agent service (Device Bridge)

**Kind**: service | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: deskagent, devices

**Architecture**: "How Freefall is wrapped"

## Summary

Reach the user's own laptop, one approved step at a time.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: freefall, skyfall, gate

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

- `aurora_contracts/adapters/freefall.py:9` `Freefall` methods: validate, build
- `aurora_contracts/adapters/skyfall.py:7` `Skyfall` methods: validate, build

### To build (proposed, not written yet)

- POST /devices/enroll
- device opens an outbound stream; receives one step
- POST /devices/{id}/step result
- Esc twice and mouse move pause on the device

## Data

Device record (person, key, platform), step log.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Device sleeps mid-step | step expires; never replayed blindly |
| 2 | Stolen device | revoke its key |
| 3 | Screen shows instructions | gate sees one step at a time and holds sends |
| 4 | Old macOS (Skyfall needs 27) | fall back to Freefall or say so |

## Cost

- Build: about 1200 lines of new production code (estimate by judgment, not measured)
- Run: Small server part; the model runs on the device for Skyfall
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Device sleeps mid-step | step expires; never replayed blindly | to write or confirm |
| 2 | Inject: Stolen device | revoke its key | to write or confirm |
| 3 | Inject: Screen shows instructions | gate sees one step at a time and holds sends | to write or confirm |
| 4 | Inject: Old macOS (Skyfall needs 27) | fall back to Freefall or say so | to write or confirm |


## Project Structure

- `aurora_contracts/adapters/freefall.py`
- `aurora_contracts/adapters/skyfall.py`

## Complexity Tracking

No constitution violation to justify.
