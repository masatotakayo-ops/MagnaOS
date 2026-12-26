"""Acceptance tests for the G2 merged master.  AURORA_MASTER=<dir> python3 -m pytest acceptance_test.py"""
import json, os, subprocess, sys
M = os.environ["AURORA_MASTER"]; sys.path.insert(0, M)
import pytest
from aurora_contracts import events, permissions as perm
from aurora_contracts import adapters as A
from aurora_contracts.gate import Gate, Held

CH = "3b241101-e2bb-4255-8caf-4136c566a962"
def owner(): return perm.Principal("olga", "Owner", clearance="restricted")
def ledger(): return events.Ledger(*events.hmac_keys())
def bot(): return perm.Principal("bot", "Member", kind="agent", owner="olga", desktops=frozenset({"plant"}))

def noca(status, requests=()):
    """A held, paused, or interrupted worker behind the E0050 follow and poll interface."""
    from aurora_contracts.job import Job
    sent, state = [], {"status": status, "steps": [], "plan": [], "requests": list(requests)}
    def transport(req):
        verb = req["argv"][1]; sent.append(verb)
        if verb == "respond": state["requests"] = []
        return json.dumps({"ok": True, "data": state})
    led = ledger(); ad = A.Noca(transport, Gate(), led)
    job = Job("t1", "olga", "plant", "p", ("bot",), ("noca",), 1, 9, ledger=led)
    ad.follow("t1", job, owner()); ad.poll("t1")
    return ad, job, sent

def test_J1_held_worker_runs_nothing_until_a_person_decides_then_resumes():
    req = {"id": "r1", "kind": "input", "status": "pending",
           "payload": {"question": "ok?", "approvals": [{"tool": "terminal", "args": {"c": "x"}}]}}
    ad, job, sent = noca("awaiting_input", [req])
    assert job.state == "held" and set(sent) == {"status"}
    item, = ad.gate.pending
    with pytest.raises(perm.Refused): ad.decide(item, bot(), "approve")
    ad.decide(item, owner(), "approve")
    assert sent[-2:] == ["respond", "resume"] and job.state == "running"

@pytest.mark.parametrize("status", ["paused", "interrupted"])
def test_J2_stalled_worker_is_on_the_decide_screen(status):
    ad, job, _ = noca(status)
    assert job.state == "held" and len(ad.gate.pending) == 1

def test_J3_ask_turns_on_quiet_hours_and_undoes_it():
    from aurora_contracts import ask, settings
    st = settings.Settings(ledger(), {}, personal=True)
    a = ask.Ask(st)
    a.request("turn on quiet hours at 10 pm", owner())
    assert st.get("me.quiet", owner()) is True and st.history[-1][4] == "ask"
    a.undo(owner())
    assert st.get("me.quiet", owner()) is False

def test_J4_a_group_with_an_agent_can_really_be_made():
    from aurora_contracts.adapters.buzz import plan_group
    members = [(owner(), "k1"), (perm.Principal("bot", "Member", kind="agent", owner="olga", desktops=frozenset({"plant"})), "k2")]
    ad = A.Buzz(lambda r: r, Gate(), ledger())
    plan = plan_group(members, "plant", "stream", "Line 3", CH)
    for op, args in plan:
        try: ad.call(members[0][0], op, "plant", args)
        except Held as h:
            ad.call(members[0][0], op, "plant", args, approval=ad.gate.approve(h.item["id"], members[0][0]))
        if op == "create_group" and hasattr(ad, "record_group"): ad.record_group(members, "plant", plan)

def test_S1_labels_come_from_the_workspace():
    ad = A.Buzz(lambda r: r, Gate(), ledger(), places={CH: perm.Place("plant")})
    with pytest.raises(perm.Refused):
        ad.call(owner(), "post", "plant", {"channel": CH, "text": "x"}, target_class="open")

def test_S2_an_uncleared_admin_cannot_approve_a_confidential_post():
    ad = A.Buzz(lambda r: r, Gate(), ledger(), places={CH: perm.Place("plant", "confidential")})
    with pytest.raises(Held) as h:
        ad.call(owner(), "post", "plant", {"channel": CH, "text": "pay list"})
    low = perm.Principal("ad", "Admin", desktops=frozenset({"plant"}), clearance="internal")
    with pytest.raises(perm.Refused): ad.gate.approve(h.value.item["id"], low)

def test_K1_spec_plan_and_tasks_have_no_contradictions():
    r = subprocess.run([sys.executable, "-B", "tools/analyze.py"], cwd=M, capture_output=True, text=True)
    assert r.returncode == 0, (r.stdout + r.stderr)[-600:]
    assert "0 findings" in r.stdout or "findings: 0" in r.stdout, r.stdout[-400:]

def test_O1_every_adapter_operation_can_be_asked_for_in_its_own_words():
    from aurora_contracts import ask
    ops = [o for c in vars(A).values() if isinstance(c, type) and hasattr(c, "ops") for o in c.ops]
    taken = 0
    for o in ops:
        try: taken += bool(ask.intent(o.ask))
        except Exception: pass
    assert taken == len(ops), "Ask accepts %d of %d adapter phrases" % (taken, len(ops))
