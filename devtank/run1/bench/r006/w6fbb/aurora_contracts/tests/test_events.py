import os, re, pytest
from helpers import stream, sign
from aurora_contracts.events import TABLE, present, _hash

def test_every_architecture_event_is_in_the_table():
    want = """worker.started worker.step worker.held worker.released worker.takeover worker.handback verify.pass
    verify.fail worker.done record.start record.stop record.step record.blocked workflow.created
    workflow.scheduled workflow.run workspace.switch decision.needed decision.done work.started budget.warn
    policy.block meeting.join meeting.end message.post""".split()
    assert sorted(TABLE) == sorted(want) and all(len(v) == 2 and all(v) for v in TABLE.values())

def test_presentation_rules():
    assert present("worker.done", quiet=True)[0] is None
    assert present("decision.needed", quiet=True)[0] == "decision"
    assert present("worker.held", reduced_motion=True)[1] == "fade"
    assert present("worker.step", ms_since_step=50)[0] is None
    assert present("worker.step", ms_since_step=110)[0] == "step"

def test_chain_detects_edit_drop_and_forgery():
    s = stream()
    for n in ("work.started", "worker.step", "verify.pass"):
        s.emit(n, "j", "plant", "agent:a", {"n": n})
    assert s.check()
    ev = [dict(e) for e in s.events]
    ev[1]["actor"] = "mia"
    assert not s.check(ev)
    ev[1]["hash"] = _hash(ev[1]); ev[1]["sig"] = "x"; ev[2]["prev"] = ev[1]["hash"]
    ev[2]["hash"] = _hash(ev[2]); ev[2]["sig"] = sign("agent:a", ev[2]["hash"])
    assert not s.check(ev)
    assert not s.check([s.events[0], s.events[2]])

def test_unknown_or_anonymous_event_refused():
    s = stream()
    with pytest.raises(ValueError):
        s.emit("worker.sleep", "j", "plant", "a")
    with pytest.raises(ValueError):
        s.emit("worker.step", "j", "plant", "")
