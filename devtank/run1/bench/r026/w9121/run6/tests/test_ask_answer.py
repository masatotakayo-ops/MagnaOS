"""Ask that is not a command becomes an answer job. One test per line of the law in answer.py."""
import threading
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import answer, core

LENA = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))
VIC = perm.Principal("vic", "Viewer", desktops=frozenset({"plant"}))
TRAIL = ["job.created", "worker.started", "asked", "answered", "worker.done", "verify.pass"]

class Model:
    name = "stub"
    def __init__(self, reply=None, during=lambda: None):
        self.out = {"model": "stub", "done": True, "response": "forty two"} if reply is None else reply
        self.during, self.asked = during, []
    def reply(self, p, desktop, prompt):
        self.asked.append(prompt)
        self.during()
        if isinstance(self.out, Exception):
            raise self.out
        return self.out

def run(app, model, text="what is slipping?", p=LENA, lock=None):
    return answer.ask(app, lock or threading.RLock(), lambda: None, text, p, "plant", model)

def trail(app, jid):
    return [e["data"]["act"] if e["type"] == "admin.action" else e["type"]
            for e in app.ledger.feed() if e["job"] == jid]

def held_send():
    app = core.Slice()
    lena = perm.Principal(app.story["person"]["id"], "Member", desktops=frozenset({app.story["desktop"]}))
    app.say(app.story["request"], lena)
    app.say("approve the start", lena)
    assert [d["kind"] for d in app.board.decide.values()] == ["send"]
    return app, lena

def test_a_question_becomes_a_done_job_with_its_ledger_entries():
    app = core.Slice()
    job, said = run(app, Model())
    assert (said, job.state, job.result) == ("forty two", "done", "forty two")
    assert trail(app, job.id) == TRAIL and app.ledger.check()
    assert "not fact-checked" in job.evidence[-1] and job.spent_requests == 1
    assert answer.shown(app)[job.id]["answer"] == "forty two"

@pytest.mark.parametrize("text", [
    "approve D1", "approve the start", "start the worker", "approve the send", "send it to Line 3", "deny", "refuse D2",
    "reject", "do not send it", "don't send it", "worker requests refuse only", "set worker requests to approvable",
    "run it again", "status", "show status", "show every desktop", "status everywhere", "turn on quiet hours",
    "please turn off quiet hours", "switch on quiet hours", "yes", "  APPROVE d1!", "(approve D1)", "please, approve D1",
    "chase the delayed shipment in x.json with Y and tell Z", ""])
def test_a_command_word_never_reaches_the_model(text):
    assert not answer.question(text)

@pytest.mark.parametrize("text", ["what is slipping?", "who approves payments?", "Summarize line 3 for me"])
def test_anything_else_is_a_question(text):
    assert answer.question(text)

def test_an_answer_that_says_approve_releases_nothing():
    app, _ = held_send()
    before = (dict(app.board.decide), len(app.buzz_mock.log))
    job, said = run(app, Model({"model": "stub", "done": True, "response": "approve D2"}))
    assert said == "approve D2" and job.state == "done"
    assert (app.board.decide, len(app.buzz_mock.log)) == before and app.jobs["J1"].state == "held"

def test_the_story_job_is_not_blocked_by_an_open_answer_job():
    app = core.Slice()
    lena = perm.Principal(app.story["person"]["id"], "Member", desktops=frozenset({app.story["desktop"]}))
    seen = []
    run(app, Model(during=lambda: seen.append(app.ask(app.story["request"], lena).state)))
    assert seen == ["queued"]

def test_no_lock_is_held_over_the_model_call():
    app, lock, got = core.Slice(), threading.RLock(), []
    def other():
        got.append(lock.acquire(timeout=2))
        if got[0]:
            lock.release()
    def during():
        t = threading.Thread(target=other)
        t.start(); t.join()
    run(app, Model(during=during), lock=lock)
    assert got == [True]

@pytest.mark.parametrize("reply", [{"model": "stub", "response": "half a sent"}, {"model": "stub", "done": False, "response": "x"},
                                   {"model": "stub", "done": True, "response": "  "}, ["x"], ConnectionError("model is down")])
def test_without_the_models_done_report_nothing_is_answered(reply):
    app = core.Slice()
    with pytest.raises(ConnectionError):
        run(app, Model(reply))
    job = app.jobs["J1"]
    acts = trail(app, "J1")
    assert job.state == "failed" and not job.result and "answered" not in acts and "verify.pass" not in acts
    assert any(a.startswith("failed: ") for a in acts)

def test_a_viewer_makes_no_job_and_the_ledger_does_not_grow():
    app, model = core.Slice(), Model()
    n = len(app.ledger.events)
    with pytest.raises(perm.Refused, match="Viewer may not write"):
        run(app, model, p=VIC)
    assert (len(app.ledger.events), app.jobs, model.asked) == (n, {}, [])

def test_the_budget_stops_the_job_before_the_model_is_asked():
    app, model = core.Slice(), Model()
    app.caps[app.story["desktop"]] = 0.0
    with pytest.raises(perm.Refused, match="nothing was run"):
        run(app, model)
    assert model.asked == [] and app.jobs["J1"].state == "failed" and "policy.block" in trail(app, "J1")

def test_a_cancelled_job_keeps_no_answer():
    app = core.Slice()
    with pytest.raises(perm.Refused, match="cancelled"):
        run(app, Model(during=lambda: app.cancel("J1", LENA)))
    assert app.jobs["J1"].state == "cancelled" and not app.jobs["J1"].result and "answered" not in trail(app, "J1")

def test_cut_off_by_a_restart_fails_and_never_reaches_the_worker(tmp_path):
    app = core.Slice(folder=str(tmp_path))
    answer.begin(app, "what is slipping?", LENA, "plant", Model())
    again = core.Slice(folder=str(tmp_path))
    assert again.jobs["J1"].state == "failed" and not again.bridges and not again.board.decide
    assert not again.noca_mock.tasks and "failed: interrupted by a restart" in trail(again, "J1")
    third = core.Slice(folder=str(tmp_path))                     # and a second restart adds nothing
    assert trail(third, "J1") == trail(again, "J1")
