# Implementation Plan: Buzz

**Branch**: `buzz` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

People and groups; AURORA adds labels and clearances from outside.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: the Buzz public interface, pinned

**Storage**: Buzz relay (Postgres, Redis 7.2)

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

Voice module with GPL espeak-ng is not used.

## Interfaces

- built `aurora_contracts/adapters/buzz.py:Buzz`
- built `aurora_contracts/adapters/buzz.py:plan_group(members, desktop, shape='stream', name='', channel='', data_class='internal', now=0.0)`
- built `aurora_contracts/adapters/base.py:Adapter.call(self, p, op_name, desktop, args=None, approval=None, **checks)`
- built `aurora_slice/buzz_live.py:LiveBuzz.as_signer(self, who)`
- built `aurora_slice/core.py:Slice.set_up_group(self, admin, channel_id, plan)`
- to build `services/buzz.py:subscribe(channels, since)`

## Data

- Ops: read_group, post, react, create_group, add_member, open_dm, canvas; labels live in AURORA's records

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| A group type refuses agents or a DM passes 9 people | mapped to a private stream | to build: event `buzz.shape_changed`; seen by: caller | `test_adapters.py::test_a_group_with_an_agent_maps_to_a_buzz_type_that_takes_agents` |
| An uncleared joiner is added | never reaches the relay | now: refusal `aurora_contracts/adapters/buzz.py:Buzz.admit`; seen by: caller | `test_adapters.py::test_an_uncleared_joiner_never_reaches_the_relay` |
| A label is lowered later | recorded once, cannot be lowered | now: refusal `aurora_contracts/adapters/buzz.py:Buzz.admit`; seen by: caller | `test_adapters.py::test_a_new_groups_label_is_recorded_once_and_cannot_be_lowered` |
| A client posts to the relay directly and skips the gate | relay is reachable only through AURORA | to build: check `event_not_in_ledger`; seen by: admin | `todo test_relay_not_published` |
| The checker loses one read back after a send | it reads again; the job ends done, not replan, and nothing is posted twice | now: event `admin.action` in `aurora_slice/core.py:Slice._hold_send_again`; seen by: admin | `test_outage.py::test_one_lost_read_back_is_read_again_and_the_job_is_done` |
| A group is set up without a yes | the whole plan is one held access change; it runs once, on the approved bytes | now: event `decision.needed` in `aurora_slice/core.py:Slice._show`; seen by: admin | `test_staging.py::test_the_group_is_set_up_only_after_one_admin_yes_and_survives_a_restart_while_held` |
| The relay is gone when an approved send runs | the unused yes is dropped, the send is held again, and it lands once when the relay is back | now: event `decision.needed` in `aurora_slice/core.py:Slice._show`; seen by: approver | `test_desktops.py::test_a_relay_that_is_gone_holds_the_send_again_and_sends_once` |
| Buzz is down when a held send is approved | the job is held again with a new Decide item and a Ledger entry, the caller gets 503, and it is sent once after a later yes | now: event `admin.action` in `aurora_slice/core.py:Slice._hold_send_again`; seen by: admin | `test_outage.py::test_buzz_down_holds_the_send_again_and_it_goes_out_once` |
| The relay stores the message but its reply or the read back is lost | held again; the next yes finds the message and does not post it twice | now: event `admin.action` in `aurora_slice/core.py:Slice._hold_send_again`; seen by: admin | `test_outage.py::test_a_lost_reply_never_posts_twice` |
| The slice dies after a send and before the job ends, Buzz away at the next start | the record is kept, the desktop waits, the check finishes when Buzz is back | now: refusal `aurora_slice/core.py:Slice.recover`; seen by: caller | `test_verify_kill.py::test_kill_before_read_back_then_relay_away` |
| The slice restarts during the outage with an approved send | it starts, holds the send again, and waits for a yes | now: event `admin.action` in `aurora_slice/core.py:Slice._hold_send_again`; seen by: admin | `test_outage.py::test_a_restart_during_the_outage_starts_and_holds_the_send` |

## Cost

- Running: not measured; no load test has run for this part.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/adapters/buzz.py` 112 lines, `aurora_contracts/adapters/base.py` 92 lines, `aurora_slice/buzz_live.py` 129 lines, `aurora_slice/core.py` 883 lines.
- To build: about 700 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_adapters.py::test_a_group_with_an_agent_maps_to_a_buzz_type_that_takes_agents`, `test_adapters.py::test_an_uncleared_joiner_never_reaches_the_relay`, `test_adapters.py::test_a_new_groups_label_is_recorded_once_and_cannot_be_lowered`, `test_outage.py::test_one_lost_read_back_is_read_again_and_the_job_is_done`, `test_staging.py::test_the_group_is_set_up_only_after_one_admin_yes_and_survives_a_restart_while_held`, `test_desktops.py::test_a_relay_that_is_gone_holds_the_send_again_and_sends_once`, `test_outage.py::test_buzz_down_holds_the_send_again_and_it_goes_out_once`, `test_outage.py::test_a_lost_reply_never_posts_twice`, `test_verify_kill.py::test_kill_before_read_back_then_relay_away`, `test_outage.py::test_a_restart_during_the_outage_starts_and_holds_the_send`.
2. To write first, each failing before its code exists:
   - `todo test_relay_not_published`: plant 'A client posts to the relay directly and skips the gate'; expect: relay is reachable only through AURORA
3. Live: Staging signs events to aurora/buzz:82f5941 and reads them back (deploy/smoke.sh).
