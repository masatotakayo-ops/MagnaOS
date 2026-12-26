import pytest
from aurora_contracts import permissions as perm
from aurora_contracts.job import Job, BadMove, next_trust

def make(ledger, **k):
    base = dict(id="J1", asked_by="mo", desktop="plant", project="line2", agents=("worker",),
                engines=("local",), budget_money=10.0, budget_requests=10, ledger=ledger)
    base.update(k)
    return Job(**base)

def types(ledger):
    return [e["type"] for e in ledger.events]

def test_job_records_its_fields(ledger):
    for k in ({"asked_by": ""}, {"desktop": ""}, {"project": ""}, {"agents": ()}, {"trust": "Root"}):
        with pytest.raises(BadMove):
            make(ledger, **k)

def test_every_state_change_is_an_event(ledger):
    j = make(ledger)
    j.start("worker"); j.step("worker", "a", 2); j.hold("worker", "Send email")
    j.release(perm.Principal("mo", "Member", desktops=frozenset({"plant"}))); j.submit("worker", "r"); j.check("checker", True, ["log"])
    assert types(ledger) == ["job.created", "worker.started", "worker.step", "worker.held",
                             "worker.released", "verify.pass"]
    assert j.state == "done" and ledger.check()

def test_only_the_checker_marks_done_and_only_with_evidence(ledger):
    j = make(ledger); j.start("worker"); j.submit("worker", "r")
    with pytest.raises(BadMove):
        j.check("worker", True, ["log"])
    with pytest.raises(BadMove):
        j.check("checker", True, [])
    assert j.state == "verifying"

def test_no_shortcut_to_done(ledger):
    j = make(ledger)
    with pytest.raises(BadMove):
        j.check("checker", True, ["log"])
    j.start("worker")
    with pytest.raises(BadMove):
        j.check("checker", True, ["log"])

def test_failed_check_replans_and_keeps_verified_steps(ledger):
    j = make(ledger); j.start("worker")
    j.step("worker", "good", 2); j.step("worker", "bad", 2); j.submit("worker", "r")
    j.check("checker", False, ["diff"], verified_steps=[0])
    assert j.state == "running" and [s.label for s in j.steps] == ["good"] and j.result == ""

def test_held_job_waits_for_a_person(ledger):
    j = make(ledger); j.start("worker"); j.hold("worker", "Pay")
    with pytest.raises(BadMove):
        j.submit("worker", "r")
    with pytest.raises(BadMove):
        j.release(perm.Principal("bot", "Owner", kind="agent"))
    for who in (perm.Principal("v", "Viewer", desktops=frozenset({"plant"})),
                perm.Principal("x", "Member", desktops=frozenset({"plant"}))):
        with pytest.raises(BadMove):
            j.release(who)
    assert j.state == "held"

def test_cancel_and_fail_emit_and_are_final(ledger):
    j = make(ledger); j.cancel("mo")
    k = make(ledger, id="J2"); k.give_up("aurora")
    assert types(ledger)[1] == "job.cancelled" and types(ledger)[-1] == "job.failed"
    for job in (j, k):
        with pytest.raises(BadMove):
            job.start("worker")

def test_budget(ledger):
    j = make(ledger)
    for _ in range(8):
        j.spend()
    assert "budget.warn" not in types(ledger)
    j.spend()                             # 9 of 10: above 80 percent
    assert types(ledger).count("budget.warn") == 1
    j.spend()
    assert types(ledger).count("budget.warn") == 1
    with pytest.raises(BadMove):
        j.spend()
    assert j.spent_requests == 10
    with pytest.raises(BadMove):
        make(ledger, id="J3").spend(money=11)

def test_trust_ladder():
    assert next_trust("Propose", 4, False) == "Propose"
    assert next_trust("Propose", 5, False) == "Act with review"
    assert next_trust("Act and report", 99, False) == "Act and report"
    assert next_trust("Act and report", 99, True) == "Act with review"
    assert next_trust("Propose", 0, True) == "Propose"

def test_release_needs_clearance_for_what_the_job_waits_on(ledger):
    from aurora_contracts.job import Job, BadMove
    j = Job("j9", "mo", "plant", "p", ("bot",), ("e",), 1.0, 5, ledger)
    j.start("bot")
    j.hold("bot", "send the pay list", "send", labels=("Personnel: confidential",))
    with pytest.raises(BadMove):
        j.release(perm.Principal("boss", "Owner"))
    j.release(perm.Principal("boss", "Owner", grants=frozenset({"Personnel: confidential"})))
    assert j.state == "running"
