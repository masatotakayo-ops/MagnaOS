# Implementation Plan: Safety gate

**Branch**: `safety-gate` | **Date**: 2026-12-26 | **Design gate**: G4

## Summary

Every effect passes one verdict: allow, hold, or block. The stricter opinion wins; approvals are single use.

## Technical Context

**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own

**Primary Dependencies**: permissions, Hover, NeMo

**Storage**: pending and approved tables in memory, mirrored in the Ledger

**Testing**: pytest, then the staging stack smoke test

**Target Platform**: Linux server; Docker staging through G5

**Constraints**: adopted parts are not forked; data stays on the server

## Constitution Check

Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.

## Project Structure

Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.

## Complexity Tracking

No violation of the constitution to justify.

## Interfaces

- built `aurora_contracts/gate.py:Gate.verdict(self, effect, screen=None)`
- built `aurora_contracts/gate.py:Gate.pass_through(self, p, op, args, effect, desktop, screen=None, approval=None, **kw)`
- built `aurora_contracts/gate.py:Gate.approve(self, item_id, approver)`
- built `aurora_contracts/permissions.py:check(p, effect, desktop, data_class='open', target_class=None, now=None)`
- built `aurora_contracts/front.py:front_call(adapter, token, verify, op, desktop, args=None, **kw)`
- to build `services/safety_gate.py:five_questions(step, screen, previous)`
- to build `services/safety_gate.py:classify_effect(capability)`

## Data

- Effects: read, write, send, delete, pay, access, credential, outside_write; pay, access, and credential may never be relaxed
- Question 1 target and 5 one clear target come from the capability card, 2 from the effect, 3 from NeMo, 4 from the checker

## Failure modes

| What breaks | What AURORA does | Detected by | Test |
|---|---|---|---|
| With the second-person setting on (off by default, the owner has not decided), an admin approves the access change they asked for | refused on both doors, another admin or the owner must say yes | now: event `policy.block` in `aurora_slice/core.py:Slice.refused_try`; seen by: admin | `test_second_person.py::test_the_asker_cannot_approve_an_access_change` |
| A rule tries to relax money, access, or credentials | the gate refuses to start | now: start `aurora_contracts/gate.py:Gate.__init__`; seen by: operator | `test_permissions.py::test_rules_may_relax_send_but_never_money_access_or_credentials` |
| An outside screen says Allow to a held effect | ignored, only tightening counts | to build: event `gate.outside_overruled`; seen by: admin | `test_permissions.py::test_outside_opinion_only_tightens` |
| A worker acts without asking | the jail leaves one port that holds it | now: event `decision.needed` in `aurora_slice/core.py:Slice._show`; seen by: approver | `test_hands.py::test_every_unasked_effect_is_held_and_nothing_happens` |
| An effect is wrongly labelled read | effect must come from the declared capability, not the label | to build: event `gate.effect_mismatch`; seen by: admin | `todo test_effect_from_capability` |

## Cost

- Running: gate_verdict under 0.001 ms; Hover keyword rules alone hold 9 of 32 risky strings (E0006), so they add nothing but tightening.
- Already written (shared files are counted in each design that uses them): `aurora_contracts/gate.py` 64 lines, `aurora_contracts/permissions.py` 161 lines, `aurora_contracts/front.py` 35 lines.
- To build: about 300 lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code.

## Test plan

1. Contract (runs now): `test_second_person.py::test_the_asker_cannot_approve_an_access_change`, `test_permissions.py::test_rules_may_relax_send_but_never_money_access_or_credentials`, `test_permissions.py::test_outside_opinion_only_tightens`, `test_hands.py::test_every_unasked_effect_is_held_and_nothing_happens`.
2. To write first, each failing before its code exists:
   - `todo test_effect_from_capability`: plant 'An effect is wrongly labelled read'; expect: effect must come from the declared capability, not the label
3. Live: run the same tests against the staging stack with the real component in place of its stand-in.
