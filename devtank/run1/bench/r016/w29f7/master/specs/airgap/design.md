# Implementation Plan: Air-gapped mode

**Kind**: service | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: airgap, network

**Architecture**: "Air-gapped mode"

## Summary

Run with no internet connection.

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: settings, ledger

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

- `aurora_slice/egress.py:14` `local`(host)
- `aurora_slice/egress.py:48` `fence`(on, refused)

### To build (proposed, not written yet)

- PUT /settings/sys.airgap
- POST /bundles (signed offline bundle) with fingerprint check

## Data

Mode flag, bundle manifests and hashes.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Process tries an outside host | refused and recorded by the audit hook |
| 2 | Child process not covered by the hook | network policy on the host must block it |
| 3 | Bad bundle | refused on fingerprint mismatch |
| 4 | Teams connector running | paused when the mode turns on |

## Cost

- Build: about 400 lines of new production code (estimate by judgment, not measured)
- Run: Negligible
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: none yet

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Process tries an outside host | refused and recorded by the audit hook | to write or confirm |
| 2 | Inject: Child process not covered by the hook | network policy on the host must block it | to write or confirm |
| 3 | Inject: Bad bundle | refused on fingerprint mismatch | to write or confirm |
| 4 | Inject: Teams connector running | paused when the mode turns on | to write or confirm |


## Project Structure

- `aurora_slice/egress.py`

## Complexity Tracking

No constitution violation to justify.
