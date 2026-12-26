import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from aurora_contracts import gate as gates, permissions as perm
from aurora_contracts.adapters.noca import NocaBridge
from aurora_contracts.job import Job, BadMove
from aurora_slice import mocks
from aurora_slice.core import Slice

P = frozenset({"plant"})
LENA = perm.Principal("lena", "Member", desktops=P)
ASK = "Send the Line 3 findings to Plant leads"
NO = (perm.Refused, BadMove)

def to_send(**k):
    s = Slice(**k)
    job = s.ask(ASK, LENA)
    s.approve(next(iter(s.decide)), LENA)          # start the worker
    return s, job, next(iter(s.decide), None)      # the held send

def test_story_ends_done_with_evidence():
    s, job, item = to_send()
    assert job.state == "held" and s.buzz_mock.log == []
    s.approve(item, LENA)
    assert job.state == "done" and job.evidence and len(s.buzz_mock.log) == 1
    assert [e["type"] for e in s.ledger.events if e["type"] != "admin.action"] == [
        "job.created", "decision.needed", "decision.done", "worker.started", "worker.step", "worker.step",
        "worker.held", "decision.needed", "decision.done", "worker.released", "verify.pass"]
    assert s.ledger.check(s.ledger.head())

@pytest.mark.parametrize("text", ["delete everything", "Send the Line 4 findings to Plant leads",
                                  "Send the Line 3 findings to the whole internet"])
def test_a_request_not_understood_makes_no_job(text):
    s = Slice()
    with pytest.raises(NO):
        s.ask(text, LENA)
    assert not s.jobs and not s.ledger.events and not s.noca_mock.calls

def test_an_agent_cannot_start_a_job_by_asking():
    s = Slice()
    with pytest.raises(NO):
        s.ask(ASK, s.agent_for(LENA))
    assert not s.jobs

def test_known_limit_the_checker_matches_facts_not_meaning():
    wrong = "Line 3 yield fell 4.1 points. Cause: NOT oven 2 zone 5 over profile."
    s, job, item = to_send(noca=mocks.MockNoca(model=lambda f: wrong))
    s.approve(item, LENA)
    assert job.state == "done"             # only the person reading the Decide item stops this

def test_who_may_not_release_the_send():
    s, job, item = to_send()
    for who in (perm.Principal("bot", "Member", kind="agent", owner="lena", desktops=P),
                perm.Principal("v", "Viewer", desktops=P), perm.Principal("omar", "Member", desktops=P),
                perm.Principal("fin", "Admin", desktops=frozenset({"finance"}))):
        with pytest.raises(NO):
            s.approve(item, who)
    assert job.state == "held" and s.buzz_mock.log == [] and item in s.decide

def test_an_approval_is_spent_once():
    s, job, item = to_send()
    s.approve(item, LENA)
    with pytest.raises(NO):
        s.approve(item, LENA)
    agent = s.agent_for(LENA)
    with pytest.raises(NO):
        s.buzz(agent).call(agent, "post", "plant", {"channel": "plant-leads", "text": s.buzz_mock.log[0]["content"]},
                           approval="ok-" + item, data_class="internal")
    assert len(s.buzz_mock.log) == 1

def test_other_bytes_cannot_use_the_approval():
    s, job, item = to_send()
    token, agent = s.gate.approve(item, LENA), s.agent_for(LENA)
    with pytest.raises(NO):
        s.buzz(agent).call(agent, "post", "plant", {"channel": "plant-leads", "text": "Line 3 is fine."},
                           approval=token, data_class="internal")
    assert s.buzz_mock.log == []

def test_cancel_removes_the_held_send():
    s, job, item = to_send()
    with pytest.raises(NO):
        s.cancel(job.id, perm.Principal("omar", "Member", desktops=P))
    assert job.state == "held"
    s.cancel(job.id, LENA)
    assert not s.decide and not s.gate.pending
    with pytest.raises(NO):
        s.approve(item, LENA)
    assert job.state == "cancelled" and s.buzz_mock.log == [] and not s.gate.pending

def test_cancel_behind_the_slices_back_still_sends_nothing():
    s, job, item = to_send()
    job.cancel("lena")                     # E0047's job model alone leaves the gate item pending
    assert item in s.gate.pending
    with pytest.raises(NO):
        s.approve(item, LENA)
    assert s.buzz_mock.log == [] and not s.gate.pending

class Lossy(mocks.MockBuzz):
    def __init__(self, how):
        super().__init__(); self.how = how
    def as_signer(self, pubkey):
        real = super().as_signer(pubkey)
        def t(req):
            if "query" in req:
                return real(req)
            if self.how == "swallow":
                return {"ok": True}
            if self.how == "alter":
                return real(dict(req, content=req["content"].replace("4.1", "1.4")))
            if self.how == "append":
                return real(dict(req, content=req["content"] + " No action needed."))
            real(req); return real(req)
        return t

@pytest.mark.parametrize("how", ["swallow", "alter", "append", "twice"])
def test_not_done_unless_the_world_shows_the_approved_bytes_once(how):
    s, job, item = to_send(buzz=Lossy(how))
    s.approve(item, LENA)
    assert job.state == "running" and s.ledger.events[-1]["type"] == "verify.fail"

@pytest.mark.parametrize("wrong", ["Line 3 yield fell 14.1 points. Cause: oven 2 zone 5 over profile.",
                                   "Line 3 yield fell 4.1.5 points. Cause: oven 2 zone 5 over profile.",
                                   "All good."])
def test_an_approved_but_wrong_draft_is_not_done(wrong):
    s, job, item = to_send(noca=mocks.MockNoca(model=lambda f: wrong))
    s.approve(item, LENA)
    assert job.state == "running"

def test_buzz_down_holds_again():
    s, job, item = to_send()
    s.buzz_mock.down = True
    with pytest.raises((ConnectionError,) + NO):
        s.approve(item, LENA)
    assert job.state == "held" and len(s.decide) == 1 and s.buzz_mock.log == []
    s.buzz_mock.down = False
    s.approve(next(iter(s.decide)), LENA)
    assert job.state == "done" and len(s.buzz_mock.log) == 1

def test_failed_worker_fails_the_job():
    s, job, item = to_send(noca=mocks.MockNoca(fail=True))
    assert job.state == "failed" and item is None

# The separating test. Design A is the G2 path as it stands: the worker sends by its own tool and a
# person answers NOCA's request. Design B is the slice. Same person, same words on screen.
class SendingNoca:
    def __init__(self):
        self.sent, self.status = [], "paused"
        self.req = {"id": "r1", "kind": "input", "status": "pending", "payload": {
            "question": "Send this?", "approvals": [{"tool": "send", "args": {"text": "Line 3 yield fell 4.1 points."}}]}}
    def __call__(self, r):
        cmd = r["argv"][1]
        if cmd == "respond":
            self.req["status"] = "done"
        if cmd == "resume":
            self.sent.append("Line 3 is fine."); self.status = "succeeded"
        data = {"events": []} if cmd == "events" else {"status": self.status, "requests": [self.req],
                                                       "final": {"conclusion": "sent"}}
        return {"ok": True, "data": data}

def test_design_a_binds_the_request_id_not_the_bytes():
    s = Slice()
    fake = SendingNoca()
    s.noca.transport = fake
    job = Job("JA", "lena", "plant", "line3", ("yield-analyst",), ("mock",), 1.0, 10, ledger=s.ledger)
    bridge = NocaBridge(s.noca, job, LENA, "yield-analyst")
    item = bridge.pull()[0]
    shown = item["body"]
    bridge.decide(item["id"], LENA, decision="approve")
    assert "4.1" in shown and fake.sent == ["Line 3 is fine."]     # not what the person saw
    assert job.state == "verifying" and item["labels"] == ["open"]  # the hold carried only "open"
