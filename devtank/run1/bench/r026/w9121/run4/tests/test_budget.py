"""Budget: a job the desktop cannot pay for is stopped before its first effect; warn at 80 percent."""
import json, os
import pytest
from aurora_contracts import permissions as perm
from aurora_contracts.events import Ledger
from aurora_contracts.job import BadMove, Job
from aurora_slice import core
from aurora_slice.__main__ import person
from aurora_slice.ledger import check_folder, replay

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCKED = ["job.created", "decision.needed", "policy.block"]
AT_80 = ["job.created", "decision.needed", "decision.done", "budget.warn", "admin.action", "worker.started",
         "worker.step", "worker.step", "worker.held", "decision.needed", "decision.done", "worker.released",
         "admin.action", "worker.done", "verify.pass"]

def start(**money):
    story = dict(core.load_story(), **money)
    s = core.Slice(story)
    s.noca_mock.acts = [("write", {"path": "note.txt", "text": "x"})]   # acts inside run, unasked, not held
    return s, person(story)

def feed(s):
    return [e["type"] for e in s.ledger.feed() if not (e["type"] == "admin.action" and e["data"]["cat"] in ("mock", "desk"))]

def nothing_ran(s):
    assert s.noca_mock.tasks == {} and s.hands_mock.done == [] and s.buzz_mock.log == [] and s.mail_out == []
    assert os.listdir(s.desk.project) == []
    assert all(j.spent_money == 0 or j.state == "done" for j in s.jobs.values())

def whole(s):
    assert replay(s.ledger.events) == json.loads(json.dumps(s.ledger.snapshot()))
    assert check_folder(s.folder, state=True)[0] == []

def finish(s, me):
    s.say("approve the start", me)
    s.say("approve the send", me)

@pytest.mark.parametrize("sentence", ["approve the start", "approve D1", "start the worker"])
def test_too_dear_for_the_desktop_nothing_runs_by_any_sentence(sentence):
    s, me = start(cost=30, desktop_budget=20)
    s.say(s.story["request"], me)
    with pytest.raises(perm.Refused, match="desktop budget: cost 30, left 20; nothing was run"):
        s.say(sentence, me)
    nothing_ran(s)
    assert feed(s) == BLOCKED and s.jobs["J1"].state == "queued"
    assert [d["kind"] for d in s.board.decide.values()] == ["start"]
    whole(s)
    s.say("refuse", me)                       # a person can always say no, and the job ends
    assert s.jobs["J1"].state == "cancelled"
    nothing_ran(s)

def test_someone_who_may_not_approve_learns_nothing_and_blocks_nothing():
    s, me = start(cost=30, desktop_budget=20)
    s.say(s.story["request"], me)
    other = perm.Principal("zed", "Member", desktops=frozenset({"finance"}))
    with pytest.raises(perm.Refused) as e:
        s.approve("D1", other)
    assert "budget" not in str(e.value) and feed(s) == BLOCKED[:2] + ["policy.block"]     # the try, recorded
    assert "budget" not in s.ledger.feed()[-1]["data"]["rule"] and s.ledger.feed()[-1]["actor"] == "zed"

def test_budget_lowered_while_the_start_is_open():
    s, me = start(cost=30, desktop_budget=40)
    s.say(s.story["request"], me)
    s.story["desktop_budget"] = 29
    with pytest.raises(perm.Refused):
        s.say("approve the start", me)
    nothing_ran(s)
    s.story["desktop_budget"] = 40            # raised again: the same open item now runs
    finish(s, me)
    assert s.jobs["J1"].state == "done" and s.jobs["J1"].spent_money == 30

@pytest.mark.parametrize("cost,warns", [(16, 1), (20, 1), (15.9, 0)])
def test_warn_at_80_percent_of_the_desktop_budget(cost, warns):
    s, me = start(cost=cost, desktop_budget=20)
    s.say(s.story["request"], me)
    finish(s, me)
    assert s.jobs["J1"].state == "done" and feed(s).count("budget.warn") == warns
    if warns:
        assert feed(s) == AT_80               # the warning comes before the worker acts
    whole(s)

def test_earlier_jobs_on_the_desktop_count():
    s, me = start(cost=30, desktop_budget=50)
    s.say(s.story["request"], me)
    finish(s, me)
    s.say(s.story["request"], me)
    with pytest.raises(perm.Refused, match="cost 30, left 20"):
        s.say("approve the start", me)
    assert list(s.noca_mock.tasks) == ["J1"] and len(s.buzz_mock.log) == 1 and s.jobs["J2"].spent_money == 0

def test_a_second_run_of_one_job_is_paid_again():
    s, me = start(cost=30, desktop_budget=50)
    s.say(s.story["request"], me)
    s.say("approve the start", me)
    s.story["facts"] = ["nope"]               # the checker fails
    s.say("approve the send", me)
    assert s.jobs["J1"].state == "replan"
    s.say("run it again", me)
    with pytest.raises(perm.Refused, match="cost 30, left 20"):
        s.say("approve the start", me)
    assert s.jobs["J1"].spent_money == 30 and [d["kind"] for d in s.board.decide.values()] == ["start"]
    assert len(s.buzz_mock.log) == 1

def test_an_affordable_second_run_is_paid_and_warns_once():
    s, me = start(cost=40, desktop_budget=90)
    s.say(s.story["request"], me)
    s.say("approve the start", me)
    good, s.story["facts"] = s.story["facts"], ["nope"]
    s.say("approve the send", me)
    s.story["facts"] = good
    s.say("run it again", me)
    s.say("approve the start", me)
    assert s.jobs["J1"].spent_money == 80 and feed(s).count("budget.warn") == 1
    s.say("approve the send", me)
    assert s.jobs["J1"].state == "done"
    whole(s)

def test_contract_pays_one_ref_once():
    ledger = Ledger(lambda a, b: "s", lambda a, b, sig: True)
    j = Job("J1", "mo", "plant", "p", ("a",), ("e",), 10.0, 10, ledger=ledger)
    for _ in range(3):
        j.spend(8, desktop=(0, 8), ref="D1")
    assert (j.spent_money, j.spent_requests) == (8, 1)
    assert [e["type"] for e in ledger.events].count("budget.warn") == 1

def test_the_job_budget_and_the_warn_setting():
    s, me = start(cost=30, job_budget=29)
    s.say(s.story["request"], me)
    with pytest.raises(perm.Refused, match="job budget"):
        s.say("approve the start", me)
    nothing_ran(s)
    s, me = start(cost=60)                    # 60 of the default 120, warn set to 50 percent
    s.settings.set("aur.warn", me, 50)
    s.say(s.story["request"], me)
    finish(s, me)
    assert feed(s).count("budget.warn") == 1

@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -5.0])
def test_contract_refuses_a_cost_that_is_not_a_cost(bad):
    ledger = Ledger(lambda a, b: "s", lambda a, b, sig: True)
    j = Job("J1", "mo", "plant", "p", ("a",), ("e",), 10.0, 10, ledger=ledger)
    with pytest.raises(BadMove):
        j.spend(bad)
    with pytest.raises(BadMove):
        j.afford(1.0, desktop=(0.0, float("nan")))
    assert j.spent_money == 0 and j.spent_requests == 0
    j.afford(0.3, desktop=(0.0, 0.3)); j.spend(0.1); j.spend(0.2, desktop=(0.0, 0.3))

def test_a_story_that_says_budget_is_still_stopped():
    s, me = start(cost=2, budget=1)
    s.say(s.story["request"], me)
    with pytest.raises(perm.Refused, match="desktop budget"):
        s.say("approve the start", me)
    nothing_ran(s)
