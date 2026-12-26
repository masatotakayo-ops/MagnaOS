# Implementation Plan: Buzz adapter

**Kind**: adapter | **Date**: 2026-12-26 | **Status**: built in part: contract code exists | **Features**: groups, people, search, channels, activity

**Architecture**: "Buzz: the team layer"

## Summary

People, groups, messages, and audit through signed events.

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
| read_group | read | Show what was said in that group | channel | none |
| post | send | Send this to the group | channel, text | none |
| react | send | React to that message | channel, event, emoji | none |
| create_group | write | Start a group | name, type | channel, visibility, label |
| add_member | access | Add them to the group | channel, pubkey, member_kind | none |
| open_dm | write | Message these people | others | none |
| canvas | write | Update the canvas | channel, text | none |

### Built (functions and classes in the master)

- `aurora_contracts/adapters/buzz.py:9` `plan_group`(members, desktop, shape, name, channel, data_class, now)
- `aurora_contracts/adapters/buzz.py:38` `Buzz` methods: new_label, admit, record, validate, build

## Data

Place records (channel, label) in the workspace.

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
| 1 | Group type refuses agents | agents join channels as bot members |
| 2 | Direct message cap of 9 including caller | plan_group splits |
| 3 | Relay down | sends stay held and are retried with the same bytes; the read-back prevents doubles |
| 4 | Classification not built in Buzz | AURORA enforces the label |

## Cost

- Build: about 350 lines of new production code (estimate by judgment, not measured)
- Run: Image aurora/buzz:82f5941 plus Postgres and Redis 7.2; memory not measured
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: `tests/test_adapters.py`; `tests/test_drift.py`

| Failure | Check | Passes when | Status |
|---|---|---|---|
| 1 | Inject: Group type refuses agents | agents join channels as bot members | to write or confirm |
| 2 | Inject: Direct message cap of 9 including caller | plan_group splits | to write or confirm |
| 3 | Inject: Relay down | sends stay held and are retried with the same bytes; the read-back prevents doubles | to write or confirm |
| 4 | Inject: Classification not built in Buzz | AURORA enforces the label | to write or confirm |

## Stand-in

MockBuzz (aurora_slice/mocks.py)

## Project Structure

- `aurora_contracts/adapters/buzz.py`

## Complexity Tracking

No constitution violation to justify.
