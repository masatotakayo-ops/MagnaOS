"""The desktop budget stops a job before anything happens, and budget.warn comes past 80 percent."""
import pytest
from aurora_contracts import permissions as perm
from test_slice import start, recorded

def run(budget, cost):
    s, me = start()
    s.story["budget"], s.story["cost"] = budget, cost
    for words in (s.story["request"], "approve the start", "approve the send"):
        try:
            s.say(words, me)
        except perm.Refused:
            pass
    return s, me, [e for e in s.ledger.feed() if e["type"] == "budget.warn"]

@pytest.mark.parametrize("budget,cost", [(1.0, 2.0), (1.0, 1.01), (0.0, 0.01)])
def test_a_job_over_budget_has_no_effect_at_all(budget, cost):
    s, _me, warns = run(budget, cost)
    assert s.jobs["J1"].state == "failed" and s.noca_mock.tasks == {} and s.buzz_mock.log == [] == s.mail_out
    assert not s.board.decide and warns == [] and recorded(s)
    assert [e["data"]["cat"] for e in s.ledger.feed() if e["type"] == "admin.action"].count("budget") == 1

@pytest.mark.parametrize("cost,warned", [(0.5, 0), (0.8, 0), (0.81, 1), (1.0, 1)])
def test_warn_past_80_percent_before_the_worker_runs(cost, warned):
    s, _me, warns = run(1.0, cost)
    kinds = [e["type"] for e in s.ledger.feed()]
    assert s.jobs["J1"].state == "done" and len(warns) == warned and recorded(s)
    assert not warned or kinds.index("budget.warn") < kinds.index("worker.started")

def test_the_next_job_sees_what_is_left():
    s, me, _ = run(1.0, 0.6)
    s.say(s.story["request"], me)
    assert s.jobs["J2"].state == "failed" and len(s.buzz_mock.log) == 1 and len(s.noca_mock.tasks) == 1
