import pytest
from helpers import stream
from aurora_contracts.job import Job, Budget, BadMove, next_trust

def job():
    s = stream()
    return s, Job("j1", "mia", "plant", "line3", ("agent:a",), Budget(10, 10), s)

def test_only_checker_with_evidence_marks_done():
    s, j = job(); j.start("agent:a"); j.step("agent:a", "read"); j.submit("agent:a", "r")
    for who in ("agent:a", "mia"):
        with pytest.raises(BadMove):
            j.verdict(who, True, ["e"])
    with pytest.raises(BadMove):
        j.verdict("checker:1", True, [""])
    j.verdict("checker:1", True, ["log.txt"])
    assert j.state == "done" and s.events[-1]["name"] == "verify.pass" and s.check()
    with pytest.raises(BadMove):
        j.start("agent:a")

def test_a_working_agent_cannot_check_itself_even_if_named_checker():
    s = stream()
    j = Job("j2", "mia", "plant", "p", ("checker:self",), Budget(1, 1), s)
    j.start("checker:self"); j.submit("checker:self", "r")
    with pytest.raises(BadMove):
        j.verdict("checker:self", True, ["e"])

def test_cannot_skip_the_check():
    _, j = job(); j.start("agent:a")
    with pytest.raises(BadMove):
        j._move("done", "agent:a")

def test_failed_check_keeps_verified_steps():
    s, j = job(); j.start("agent:a"); j.step("agent:a", "one"); j.step("agent:a", "two"); j.submit("agent:a", "r")
    j.verdict("checker:1", False, verified=[0])
    assert j.state == "running" and [x["what"] for x in j.steps] == ["one"] and s.events[-1]["name"] == "verify.fail"

def test_hold_and_release_are_events():
    s, j = job(); j.start("agent:a"); j.hold("agent:a")
    with pytest.raises(BadMove):
        j.step("agent:a", "x")
    with pytest.raises(BadMove):
        j.release("agent:a")
    j.release("mia")
    assert [e["name"] for e in s.events] == ["work.started", "worker.held", "worker.released"]

def test_budget_warns_past_80_and_stops():
    b = Budget(10, 10)
    assert b.charge(8) == "ok"
    assert b.charge(1) == "warn"
    assert b.charge(5) == "stop" and b.spent == 9
    with pytest.raises(ValueError):
        b.charge(-1)

def test_earned_autonomy():
    assert next_trust("propose", 4, False) == "propose"
    assert next_trust("propose", 5, False) == "act_with_review"
    assert next_trust("act_and_report", 9, True) == "act_with_review"
