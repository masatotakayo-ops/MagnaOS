import os, socket, subprocess, sys
import pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aurora_contracts import events, gate as gates, permissions as perm
from aurora_contracts.adapters import ALL
from aurora_slice import demo, mocks

PLANT = frozenset({"plant"})
OWNER = perm.Principal("maya", "Owner", desktops=PLANT, clearance="restricted")

def world(**kw):
    return mocks.World(events.Ledger(*events.hmac_keys()), **kw)

def test_every_adapter_is_a_stand_in_or_sealed():
    w = world()
    assert set(w.adapters) == {c.component for c in ALL}
    for name, ad in w.adapters.items():
        if name not in mocks.STAND_INS:
            with pytest.raises(perm.Refused, match="not wired"):
                ad.transport({"call": "x"})
    assert w.adapters["buzz"].transport({"kind": 9, "tags": [], "content": ""})["ok"]

def test_only_the_transport_is_replaced():
    w = world()
    for cls in ALL:
        ad = w.adapters[cls.component]
        assert type(ad) is cls and ad.gate is w.gate and ad.ledger is w.ledger
        assert not {"call", "validate", "build", "admit", "record", "screen"} & set(vars(ad))

def test_the_mock_list_is_signed_before_any_effect():
    w = world()
    r = mocks.report(w.ledger)
    assert len(w.ledger.events) == len(mocks.STAND_INS) + len(mocks.NOT_RUN_HERE)
    assert set(r["mocked"]) == set(mocks.STAND_INS) and all(m["calls"] is None for m in r["mocked"].values())
    assert all(m["replaces"] and m["why"] for m in r["mocked"].values())
    done, job, held, item = demo.story()
    first = [e["data"]["cat"] for e in done.ledger.events if e["type"] == "admin.action"]
    assert done.ledger.events[0]["data"]["act"] == "declared" and first.index("noca") >= len(w.ledger.events)

def test_calls_are_counted_at_the_transport():
    seen = []
    real = mocks.StandInNoca.__call__
    mocks.StandInNoca.__call__ = lambda self, req: (seen.append(req), real(self, req))[1]
    try:
        w, *_ = demo.story()
    finally:
        mocks.StandInNoca.__call__ = real
    r = mocks.report(w.ledger)
    assert len(seen) > 0 and r["mocked"]["noca"]["calls"] == len(seen)
    assert r["mocked"]["buzz"]["calls"] == 0

def test_a_changed_ledger_gives_no_list():
    w, *_ = demo.story()
    w.ledger.events[0]["data"]["obj"] = "noca | the real NOCA | live"
    with pytest.raises(perm.Refused):
        mocks.report(w.ledger)

def test_the_not_run_list_is_complete_and_claims_only_what_ran():
    assert set(mocks.NOT_RUN_HERE) == {"GPU", "KVM", "Incus", "macOS", "real NOCA desktops"}
    assert all(v is None or v in mocks.STAND_INS for v in mocks.NOT_RUN_HERE.values())
    w = world(); w.close()
    idle = mocks.text(mocks.report(w.ledger))
    assert "stood in by" not in idle and "KVM: noca stand-in not exercised" in idle
    ran = mocks.text(mocks.report(demo.story()[0].ledger))
    assert "KVM: stood in by noca" in ran and "macOS: not used by this slice" in ran

def shape(x, at="", out=None):
    out = set() if out is None else out
    out.add((at, type(x).__name__))
    if isinstance(x, dict):
        for k, v in x.items():
            shape(v, at + "." + k, out)
    elif isinstance(x, list):
        for v in x:
            shape(v, at + "[]", out)
    return out

def ask(n, op, task="J1", **flags):
    return n({"argv": ["noca-agent", op, "--task-id=" + task] + ["--%s=%s" % (k.replace("_", "-"), v) for k, v in flags.items()]})

@pytest.mark.parametrize("decision", ["approve", "deny"])
def test_stand_in_replies_have_the_shape_real_noca_printed(decision):
    real = set()
    for run in mocks.RECORDED.values():
        for c in run:
            real |= {(c["op"],) + s for s in shape(c["out"])}
    n = mocks.StandInNoca()
    got = [("run", ask(n, "run", query="q", mode="sequential"))]
    rid = ask(n, "status")["data"]["requests"][0]["id"]
    got += [("events", ask(n, "events", after=0)), ("status", ask(n, "status")),
            ("respond", ask(n, "respond", request_id=rid, decision=decision)), ("resume", ask(n, "resume")),
            ("events", ask(n, "events", after=17)), ("status", ask(n, "status"))]
    for op, out in got:
        assert out["ok"] is True
        assert {(op,) + s for s in shape(out)} <= real, op
    assert got[-1][1]["data"]["status"] == {"approve": "succeeded", "deny": "failed"}[decision]
    assert min(e["seq"] for e in got[-2][1]["data"]["events"]) > 17

def test_the_stand_in_refuses_what_noca_refuses():
    n = mocks.StandInNoca()
    assert ask(n, "status")["ok"] is False                       # unknown task
    assert ask(n, "run", query="q", mode="sequential")["ok"]
    assert ask(n, "run", query="q", mode="sequential")["ok"] is False
    assert ask(n, "resume")["ok"] is False                       # nothing answered yet
    rid = ask(n, "status")["data"]["requests"][0]["id"]
    assert ask(n, "respond", request_id="other", decision="approve")["ok"] is False
    assert ask(n, "respond", request_id=rid, decision="always")["ok"] is False
    assert ask(n, "respond", request_id=rid, decision="approve")["ok"]      # control
    assert ask(n, "respond", request_id=rid, decision="deny")["ok"] is False
    assert ask(n, "resume")["ok"] and ask(n, "resume")["ok"] is False

@pytest.mark.parametrize("reach", [
    lambda: socket.socket().connect(("127.0.0.1", 9)),
    lambda: socket.socket().connect_ex(("127.0.0.1", 9)),
    lambda: subprocess.run(["true"]),
    lambda: os.system("true"),
    lambda: os.posix_spawn("/bin/true", ["true"], {}),
])
def test_a_mocked_run_cannot_reach_anything_real(reach):
    with mocks.fence():
        with pytest.raises(perm.Refused, match="fence"):
            reach()

def test_the_story_runs_inside_the_fence(monkeypatch):
    monkeypatch.setattr(mocks.StandInNoca, "__call__", lambda self, req: subprocess.run(["true"]))
    with pytest.raises(perm.Refused, match="fence"):
        demo.story()

@pytest.mark.parametrize("decision,held,end", [("approve", "held", "done"), ("deny", "held", "failed")])
def test_the_story_on_the_stand_ins(decision, held, end):
    w, job, was, item = demo.story(decision)
    assert (was, job.state) == (held, end) and w.ledger.check()
    assert "Hartwell" in item["body"]

def test_a_group_post_waits_in_decide_and_then_reaches_the_in_memory_relay():
    w = world(places={"ops": perm.Place("plant", "internal", False, frozenset({"maya"}))})
    buzz, args = w.adapters["buzz"], {"channel": "ops", "text": "Order 4471 ships Friday."}
    with pytest.raises(gates.Held) as h:
        buzz.call(OWNER, "post", "plant", args)
    assert w.parts["buzz"].sent == []
    buzz.call(OWNER, "post", "plant", args, approval=w.gate.approve(h.value.item["id"], OWNER))
    assert [e["content"] for e in w.parts["buzz"].sent] == ["Order 4471 ships Friday."]
    assert w.calls["hover"] == 2
