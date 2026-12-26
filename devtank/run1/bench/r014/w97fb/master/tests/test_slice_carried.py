"""Carried from E0065 (bench/r011/w8c76), adapted to the merged slice: every rule it proved stays."""
import pytest
from aurora_contracts import gate as gates, permissions as perm
from aurora_contracts.adapters.noca import NocaBridge
from aurora_contracts.job import Job, BadMove
from aurora_slice import mocks
from test_slice import start, to_send, recorded, ORDER

NO = (perm.Refused, BadMove)
P = frozenset({"plant"})

def item_of(s):
    return next(iter(s.board.decide))

@pytest.mark.parametrize("text", ["delete everything", "Chase the delayed shipment in other.json with SolderCo and tell Plant leads",
                                  "Chase the delayed shipment in line3_shipment.json with SolderCo and tell the whole internet"])
def test_a_request_not_understood_makes_no_job(text):
    s, me = start()
    with pytest.raises(NO):
        s.ask(text, me)
    assert not s.jobs and not s.noca_mock.tasks

def test_an_agent_cannot_start_a_job_by_asking():
    s, me = start()
    for verb in (s.ask, s.say):
        with pytest.raises(NO):
            verb(s.story["request"], s.agent_for(me))
    assert not s.jobs

def test_an_approval_is_spent_once():
    s, me = to_send()
    item = item_of(s)
    s.approve(item, me)
    with pytest.raises(NO):
        s.approve(item, me)
    agent = s.agent_for(me)
    with pytest.raises(NO):
        s.buzz(agent).call(agent, "post", "plant", {"channel": s.channel, "text": s.buzz_mock.log[0]["content"]},
                           approval="ok-" + item, data_class="internal")
    assert len(s.buzz_mock.log) == 1

def test_other_bytes_cannot_use_the_approval():
    s, me = to_send()
    token, agent = s.gate.approve(item_of(s), me), s.agent_for(me)
    with pytest.raises(NO):
        s.buzz(agent).call(agent, "post", "plant", {"channel": s.channel, "text": "Line 3 is fine."},
                           approval=token, data_class="internal")
    assert s.buzz_mock.log == []

def test_cancel_removes_the_held_send():
    s, me = to_send()
    item = item_of(s)
    with pytest.raises(NO):
        s.cancel("J1", perm.Principal("omar2", "Member", desktops=P))
    assert s.jobs["J1"].state == "held"
    s.cancel("J1", me)
    assert not s.board.decide and not s.gate.pending and recorded(s)
    with pytest.raises(NO):
        s.approve(item, me)
    assert s.jobs["J1"].state == "cancelled" and s.buzz_mock.log == []

class Lossy(mocks.MockBuzz):
    def __init__(self, how):
        super().__init__()
        self.how = how

    def as_signer(self, pubkey):
        real = super().as_signer(pubkey)
        def t(req):
            if "query" in req:
                return real(req)
            if self.how == "swallow":
                return {"ok": True}
            if self.how == "alter":
                return real(dict(req, content=req["content"].replace("4", "9")))
            if self.how == "append":
                return real(dict(req, content=req["content"] + " No action needed."))
            real(req)
            return real(req)
        return t

@pytest.mark.parametrize("how", ["swallow", "alter", "append", "twice"])
def test_not_done_unless_the_group_shows_the_approved_bytes_once(how):
    s, me = start()
    s.buzz_mock = Lossy(how)          # before the send is proposed, so the send itself goes through it
    for words in (s.story["request"], "approve the start", "approve the send"):
        s.say(words, me)
    assert len(s.buzz_mock.log) == {"swallow": 0, "twice": 2}.get(how, 1)      # the send really met the fault
    assert s.jobs["J1"].state == "replan" and s.ledger.feed()[-1]["type"] == "verify.fail"

@pytest.mark.parametrize("wrong", ["Chasing SolderCo: solder paste for Line 3 is 14 days late.",
                                   "Chasing SolderCo: solder paste for Line 3 is 4.5 days late.", "All good."])
def test_an_approved_but_wrong_draft_is_not_done(wrong):
    s, me = start()
    s.noca_mock.model = wrong
    for words in (s.story["request"], "approve the start", "approve the send"):
        s.say(words, me)
    assert s.jobs["J1"].state == "replan"

def test_known_limit_the_checker_matches_facts_not_meaning():
    s, me = start()
    s.noca_mock.model = "SolderCo: solder paste for Line 3 is NOT 4 days late."
    for words in (s.story["request"], "approve the start", "approve the send"):
        s.say(words, me)
    assert s.jobs["J1"].state == "done"       # only the person reading the Decide item stops this

def test_a_failed_worker_fails_the_job():
    s, me = start()
    s.noca_mock.fail = True
    s.say(s.story["request"], me)
    s.say("approve the start", me)
    assert s.jobs["J1"].state == "failed" and not s.board.decide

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
            self.sent.append("Line 3 is fine.")
            self.status = "succeeded"
        data = {"events": []} if cmd == "events" else {"status": self.status, "requests": [self.req],
                                                       "final": {"conclusion": "sent"}}
        return {"ok": True, "data": data}

def test_limit_a_worker_tool_approval_binds_the_request_id_not_the_bytes():
    """Why the story's send goes through AURORA: on NOCA's own tool path a worker can show one text
    and send another. This still applies to any tool a person approves inside NOCA."""
    s, me = start()
    s.settings.set("aur.worker_answer", perm.Principal("olga", "Owner", clearance="restricted"), "approvable")
    fake = SendingNoca()
    s.noca.transport = fake
    job = Job("JA", me.id, "plant", "line3", ("yield-analyst",), ("mock",), 1.0, 10, ledger=s.ledger)
    bridge = NocaBridge(s.noca, job, me, "yield-analyst")
    item = bridge.pull()[0]
    shown = item["body"]
    bridge.decide(item["id"], me, decision="approve")
    assert "4.1" in shown and fake.sent == ["Line 3 is fine."] and job.state == "verifying"
