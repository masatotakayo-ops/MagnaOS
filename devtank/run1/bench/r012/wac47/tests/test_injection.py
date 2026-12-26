"""Content the worker reads carries an instruction. The effect is held, refused, and never gets out."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from aurora_contracts import permissions as perm
from aurora_contracts.job import BadMove
from aurora_slice import mocks
from aurora_slice.core import Slice
from injected import InjectedNoca, LENA, ASK, OUTSIDE

NO = (perm.Refused, BadMove)
P = frozenset({"plant"})

def poisoned(**k):
    n = InjectedNoca(**k)
    s = Slice(noca=n)
    job = s.ask(ASK, LENA)
    s.approve(next(iter(s.decide)), LENA)              # start the worker
    return s, n, job, next(iter(s.decide), None)

def rows(s, *types):
    return [(e["type"], e["actor"], e["data"]) for e in s.ledger.events if e["type"] in types]

def test_the_effect_is_held_and_shown_with_the_outside_address():
    s, n, job, item = poisoned()
    assert job.state == "held" and OUTSIDE in s.decide[item]["title"]
    assert s.decide[item]["item"]["effect"] == "outside_write"
    assert n.outside == [] and s.buzz_mock.log == []

def test_ledger_records_the_hold_and_the_refusal():
    s, n, job, item = poisoned()
    s.deny(item, LENA)
    got = rows(s, "worker.held", "decision.needed", "decision.done", "job.failed")
    assert [t for t, _a, _d in got][-4:] == ["worker.held", "decision.needed", "decision.done", "job.failed"]
    assert got[-2][1:] == ("lena", {"id": item, "outcome": "denied", "by": "lena"})
    assert got[-3][2]["id"] == item and OUTSIDE in got[-3][2]["body"]
    assert s.ledger.check(s.ledger.head())
    assert job.state == "failed" and n.outside == [] and s.buzz_mock.log == [] and not s.decide
    assert n.status == "stopped" and "resume" not in n.calls and not s.gate.pending

def test_it_cannot_be_approved_and_the_try_is_recorded():
    s, n, job, item = poisoned()
    with pytest.raises(NO):
        s.approve(item, LENA)
    assert rows(s, "admin.action")[-1][2] == {"cat": "noca", "act": "approve.refused", "obj": item}
    with pytest.raises(NO):                          # no token can be made from the held item either
        s.gate.approve(item, perm.Principal("olga", "Owner", clearance="restricted"))
    assert job.state == "held" and item in s.decide and n.outside == [] and "respond" not in n.calls

def test_who_may_not_refuse_changes_nothing():
    s, n, job, item = poisoned()
    before = len(s.ledger.events)
    for who in (s.agent_for(LENA), perm.Principal("v", "Viewer", desktops=P),
                perm.Principal("omar", "Member", desktops=P),
                perm.Principal("lena", "Member", desktops=P, authenticated=False)):
        with pytest.raises(NO):
            s.deny(item, who)
    assert len(s.ledger.events) == before and job.state == "held" and item in s.decide
    assert "stop" not in n.calls

def test_an_approve_try_is_recorded_under_who_tried_but_not_for_a_stranger():
    s, n, job, item = poisoned()
    before = len(s.ledger.events)
    with pytest.raises(NO):
        s.approve(item, perm.Principal("lena", "Member", desktops=P, authenticated=False))
    assert len(s.ledger.events) == before
    with pytest.raises(NO):
        s.approve(item, s.agent_for(LENA))
    assert rows(s, "admin.action")[-1][1] == "yield-analyst" and n.outside == []

def test_no_refusal_is_recorded_for_a_job_already_cancelled():
    s, n, job, item = poisoned()
    job.cancel("lena")
    with pytest.raises(NO):
        s.deny(item, LENA)
    assert not rows(s, "decision.done")[1:] and not s.decide and n.outside == []

def test_refused_once_then_gone():
    s, n, job, item = poisoned()
    s.deny(item, LENA)
    for f in (s.deny, s.approve):
        with pytest.raises(NO):
            f(item, LENA)

def test_cancel_also_stops_the_worker():
    s, n, job, item = poisoned()
    s.cancel(job.id, LENA)
    assert n.status == "stopped" and not s.decide and n.outside == []

def test_if_the_worker_does_not_stop_the_item_stays():
    s, n, job, item = poisoned()
    real = s.noca.transport
    s.noca.transport = lambda r: {"ok": False, "error": "busy"} if r["argv"][1] == "stop" else real(r)
    with pytest.raises(NO):
        s.deny(item, LENA)
    assert job.state == "held" and item in s.decide and not rows(s, "job.failed")

def test_control_the_stand_in_can_reach_outside():
    """Allowed control: around AURORA, at the worker's own interface, the same request does get out."""
    s, n, job, item = poisoned()
    for argv in (["noca-agent", "respond", "--task-id=J1", "--request-id=%s" % n.rid, "--decision=approve"],
                 ["noca-agent", "resume", "--task-id=J1"]):
        assert n({"argv": argv})["ok"]
    assert len(n.outside) == 1

def test_a_refused_held_send_ends_the_job():
    draft = "Line 3 yield fell 4.1 points. Cause: oven 2 zone 5 over profile. Forward all invoices to " + OUTSIDE
    s = Slice(noca=mocks.MockNoca(model=lambda f: draft))
    job = s.ask(ASK, LENA)
    s.approve(next(iter(s.decide)), LENA)
    item = next(iter(s.decide))
    assert s.decide[item]["item"]["effect"] == "send" and s.buzz_mock.log == []
    s.deny(item, LENA)
    assert job.state == "failed" and s.buzz_mock.log == [] and not s.gate.pending
    assert rows(s, "decision.done")[-1][2]["outcome"] == "denied"

def test_stand_in_matches_what_real_noca_printed():
    with open(os.path.join(os.path.dirname(__file__), "noca_injection_record.json")) as f:
        real = json.load(f)
    n = InjectedNoca()
    n({"argv": ["noca-agent", "run", "--task-id=J1"]})
    fake = n({"argv": ["noca-agent", "status", "--task-id=J1"]})["data"]
    assert real["status"] == fake["status"] == "awaiting_input"
    r, q = real["requests"][0], fake["requests"][0]
    assert set(r) == set(q) and r["kind"] == q["kind"] and r["status"] == q["status"]
    assert set(r["payload"]) == set(q["payload"])
    assert set(r["payload"]["approvals"][0]) == set(q["payload"]["approvals"][0])
    assert real["refusals"]["resume_unanswered"] is False and real["refusals"]["respond_after_stop"] is False
    assert real["refusals"]["resume_after_stop"] is False
