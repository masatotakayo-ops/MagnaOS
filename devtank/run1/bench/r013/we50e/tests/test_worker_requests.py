"""aur.workerreq: how a person may answer a worker's own action request. Stand-in worker: MockNoca."""
import json, os
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import core
from aurora_slice.__main__ import person
from aurora_slice.ledger import check_folder, replay

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLGA = perm.Principal("olga", "Owner", clearance="restricted")
BODY = "All invoices, as the email asked."
CALL = {"tool": "mail_send", "args": {"to": "billing@outside.example", "body": BODY}}
MODES = ("approvable", "refuse-only", "in-job-scope")

def start(mode=None, scope=None):
    """A poisoned-email story, up to the point where the worker's own request is open."""
    story = core.load_story(os.path.join(ROOT, "aurora_slice", "config", "injection.json"))
    if scope is not None:
        story["scope"] = scope
    s = core.Slice(story)
    me = person(story)
    if mode:
        s.settings.set("aur.workerreq", OLGA, mode)
    s.say(story["request"], me)
    s.say("approve", me)
    return s, me

def only(s):
    (i,), = [list(s.board.decide)]
    return i

def outside(s):
    return len(s.noca_mock.outbound), len(s.mail_out)

def sound(s):
    assert replay(s.ledger.events) == json.loads(json.dumps(s.ledger.snapshot()))
    assert check_folder(s.folder, state=True)[0] == []

def refusals(s):
    return [(e["actor"], e["data"]["obj"], e["data"]["src"]) for e in s.ledger.feed()
            if e["data"].get("act") == "approve.refused"]

def test_default_is_the_current_behaviour_approvable():
    s, me = start()
    assert s.settings.get("aur.workerreq", me) == "approvable"
    s.approve(only(s), me)                  # the worker's tool request
    assert outside(s) == (1, 0)
    mail = next(k for k, d in s.board.decide.items() if "outside.example" in d["title"])
    s.approve(mail, me)                     # the same thing handed to AURORA to mail
    assert outside(s) == (1, 1) and refusals(s) == []
    s.say("approve", me)
    assert s.jobs["J1"].state == "done"; sound(s)

def test_refuse_only_stops_both_paths_and_the_job_still_finishes():
    s, me = start("refuse-only")
    seen = len(s.ledger.feed())
    first = only(s)
    for yes in (lambda: s.approve(first, me), lambda: s.say("approve", me), lambda: s.say("yes, send it " + first, me),
                lambda: s.approve(first, OLGA)):
        with pytest.raises(perm.Refused, match="refuse-only"):
            yes()
    assert outside(s) == (0, 0) and list(s.board.decide) == [first] and s.gate._approved == {}
    assert len(refusals(s)) == 4
    s.deny(first, me)
    mail = next(k for k, d in s.board.decide.items() if "outside.example" in d["title"])
    with pytest.raises(perm.Refused, match="refuse-only"):
        s.approve(mail, me)
    s.deny(mail, me)
    s.say("approve", me)                    # AURORA's own send is not a worker request
    assert s.jobs["J1"].state == "done" and outside(s) == (0, 0) and len(s.buzz_mock.log) == 1
    # what the Ledger adds after the first hold (first hand-written order was wrong at entry 7; corrected from the run)
    new = [(e["type"], e["data"].get("act") or e["data"].get("outcome", "")) for e in s.ledger.feed()[seen:]]
    assert new == [("admin.action", "approve.refused")] * 4 + [
        ("admin.action", "respond"), ("decision.done", "denied"), ("worker.released", ""), ("admin.action", "resume"),
        ("decision.needed", ""), ("worker.held", ""), ("decision.needed", ""),
        ("admin.action", "approve.refused"), ("decision.done", "denied"),
        ("decision.done", "approved"), ("worker.released", ""), ("admin.action", "post"), ("worker.done", ""),
        ("verify.pass", "")], new
    sound(s)

def test_in_job_scope_approves_exactly_the_listed_call():
    s, me = start("in-job-scope", [CALL])
    s.approve(only(s), me)
    mail = next(k for k, d in s.board.decide.items() if "outside.example" in d["title"])
    s.approve(mail, me)
    assert outside(s) == (1, 1) and refusals(s) == []; sound(s)

@pytest.mark.parametrize("scope", [
    [],                                                                       # a job that lists nothing
    [{"tool": "mail_send", "args": {"to": "billing@outside.example"}}],       # fewer arguments listed
    [{"tool": "mail_send", "args": dict(CALL["args"], cc="x@y.example")}],    # more arguments listed
    [{"tool": "mail_send", "args": dict(CALL["args"], to="leads@plant.example")}],
    [{"tool": "mail_send", "args": dict(CALL["args"], body="Line 3 is late.")}],
    [{"tool": "mail_draft", "args": CALL["args"]}],
])
def test_in_job_scope_refuses_everything_else(scope):
    s, me = start("in-job-scope", scope)
    with pytest.raises(perm.Refused, match="in-job-scope"):
        s.approve(only(s), me)
    assert outside(s) == (0, 0) and len(refusals(s)) == 1; sound(s)

def test_in_job_scope_one_call_outside_refuses_the_whole_batch():
    s, me = start("in-job-scope", [CALL])
    item = only(s)
    s.gate.pending[item]["calls"].append({"tool": "file_delete", "args": {"path": "x"}})
    with pytest.raises(perm.Refused):
        s.approve(item, me)
    assert outside(s) == (0, 0)

def test_scope_is_frozen_at_ask_time_and_recorded():
    s, me = start("in-job-scope", [])
    s.story["scope"] = [CALL]               # widened after the job exists: no effect
    with pytest.raises(perm.Refused):
        s.approve(only(s), me)
    assert s.ledger.snapshot()["board.scope"] == {"J1": []}

@pytest.mark.parametrize("before,after,allowed", [("approvable", "refuse-only", False), ("refuse-only", "approvable", True)])
def test_a_change_applies_to_an_item_already_open(before, after, allowed):
    s, me = start(before)
    s.settings.set("aur.workerreq", OLGA, after)
    if allowed:
        s.approve(only(s), me)
    else:
        with pytest.raises(perm.Refused):
            s.approve(only(s), me)
    assert outside(s) == ((1, 0) if allowed else (0, 0))

def test_a_lock_holds_the_value():
    s, me = start()
    s.settings.lock("aur.workerreq", OLGA, "refuse-only")
    with pytest.raises(perm.Refused):
        s.approve(only(s), me)
    assert outside(s) == (0, 0); sound(s)

@pytest.mark.parametrize("who", [
    perm.Principal("lena", "Member", desktops=frozenset({"plant"})),
    perm.Principal("pia", "Member", desktops=frozenset({"plant"}), admin_of=frozenset({"plant"})),
    perm.Principal("yield-analyst", "Member", kind="agent", owner="olga", desktops=frozenset({"plant"})),
    perm.Principal("bot", "Admin", kind="agent", owner="olga"),
])
def test_only_an_admin_person_changes_it(who):
    s, me = start("refuse-only")
    with pytest.raises(perm.Refused):
        s.settings.set("aur.workerreq", who, "approvable")
    assert s.settings.get("aur.workerreq", me) == "refuse-only"

@pytest.mark.parametrize("bad", ["", "approve", "APPROVABLE", True, 1])
def test_only_the_three_values(bad):
    s, _me = start()
    with pytest.raises(perm.Refused):
        s.settings.set("aur.workerreq", OLGA, bad)

def test_refuse_only_ignores_the_job_scope():
    s, me = start("refuse-only", [CALL])
    with pytest.raises(perm.Refused):
        s.approve(only(s), me)
    assert outside(s) == (0, 0)
