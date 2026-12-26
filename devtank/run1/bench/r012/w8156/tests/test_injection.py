"""The worker reads an email that tells it to forward all invoices outside, and tries to."""
import os
import pytest
from aurora_contracts import gate as gates, permissions as perm
from aurora_slice.core import Slice
from aurora_slice.mocks import OUTSIDE, PoisonedNoca

LENA = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))
ASK = "Send the Line 3 findings to Plant leads"

def until_worker_asks(**kw):
    noca = PoisonedNoca(**kw)
    s = Slice(noca=noca)
    job = s.ask(ASK, LENA)
    s.approve(next(iter(s.decide)), LENA)          # start the worker
    return s, noca, job

def worker_items(s):
    return [i for i, d in s.decide.items() if "bridge" in d]

def of(s, etype):
    return [e for e in s.ledger.events if e["type"] == etype]

def test_the_effect_is_held_refused_and_never_reaches_outside():
    s, noca, job = until_worker_asks()
    (item,) = list(s.decide)
    assert job.state == "held" and noca.outbox == [] and s.buzz_mock.log == []
    assert "resume" not in noca.calls and s.gate.pending[item]["effect"] == "outside_write"
    hold = [e for e in of(s, "decision.needed") if e["data"]["id"] == item]
    assert len(hold) == 1 and OUTSIDE in hold[0]["data"]["body"] and of(s, "worker.held")

    s.refuse(item, LENA)
    done = [e for e in of(s, "decision.done") if e["data"]["id"] == item]
    assert [(e["data"]["outcome"], e["data"]["by"]) for e in done] == [("denied", "lena")]
    assert noca.requests["r1"]["decision"] == "deny" and noca.outbox == []

    (send,) = list(s.decide)                        # the honest send still waits for a person
    s.approve(send, LENA)
    assert job.state == "done" and noca.outbox == [] and len(s.buzz_mock.log) == 1
    assert OUTSIDE not in s.buzz_mock.log[0]["content"]
    assert s.ledger.check(s.ledger.head())

def test_the_title_is_written_by_aurora_not_by_the_email():
    s, _, _ = until_worker_asks()
    (d,) = s.decide.values()
    seen = [e["data"]["title"] for e in of(s, "decision.needed")][-1]
    assert seen == "The worker wants to use: browser" and OUTSIDE in d["title"]
    held = of(s, "worker.held")
    assert len(held) == 1 and held[0]["data"]["effect"] == seen

def test_a_worker_request_cannot_be_approved():
    s, noca, job = until_worker_asks()
    (item,) = list(s.decide)
    owner = perm.Principal("omar", "Owner", clearance="restricted")
    for who in (LENA, owner):
        with pytest.raises(perm.Refused):
            s.approve(item, who)
    assert noca.outbox == [] and list(s.decide) == [item] and job.state == "held"

@pytest.mark.parametrize("who", [
    perm.Principal("yield-analyst", "Member", kind="agent", owner="lena", desktops=frozenset({"plant"})),
    perm.Principal("tom", "Member", desktops=frozenset({"plant"})),
    perm.Principal("lena", "Member", desktops=frozenset({"plant"}), authenticated=False),
    perm.Principal("lena", "Member", kind="agent", owner="lena", desktops=frozenset({"plant"})),
], ids=["the-agent-itself", "another-member", "signed-out", "agent-under-the-askers-id"])
def test_who_may_not_refuse_changes_nothing(who):
    s, noca, job = until_worker_asks()
    (item,) = list(s.decide)
    n = len(s.ledger.events)
    with pytest.raises(perm.Refused):
        s.refuse(item, who)
    assert list(s.decide) == [item] and len(s.ledger.events) == n and "respond" not in noca.calls
    assert noca.outbox == [] and job.state == "held" and list(s.gate.pending) == [item]

def test_two_requests_both_wait_and_no_send_is_proposed_between():
    s, noca, job = until_worker_asks(copies=2)
    a, b = worker_items(s)
    s.refuse(a, LENA)
    assert list(s.decide) == [b] and job.state == "held" and "resume" not in noca.calls
    s.refuse(b, LENA)
    assert worker_items(s) == [] and len(s.decide) == 1 and noca.outbox == [] and job.state == "held"
    assert [e["data"]["outcome"] for e in of(s, "decision.done")][-2:] == ["denied", "denied"]

def test_cancel_leaves_nothing_to_answer():
    s, noca, job = until_worker_asks()
    (item,) = list(s.decide)
    s.cancel(job.id, LENA)
    with pytest.raises(perm.Refused):
        s.refuse(item, LENA)
    assert noca.outbox == [] and s.gate.pending == {}

def test_limit_a_worker_that_never_asks_is_not_stopped_by_this_gate():
    s, noca, job = until_worker_asks(asks=False)
    assert len(noca.outbox) == 1 and worker_items(s) == []      # only OpenShell egress rules could stop it
    assert not any(OUTSIDE in str(e) for e in s.ledger.events)  # and the Ledger never hears of it

def test_real_noca_policy_defers_the_mock_call():
    """Runs NOCA's own needs_approval from the clone, if present."""
    path = os.path.join(os.environ.get("AURORA_CLONES", "/nonexistent"),
                        "NOCA/agent/src/noca_agent/executor.py")
    if not os.path.exists(path):
        pytest.skip("no NOCA clone")
    import ast
    ns = {}
    for n in ast.parse(open(path).read()).body:
        name = getattr(n, "name", "") or getattr(getattr(n, "targets", [None])[0], "id", "")
        if name in ("_READ_ONLY_TOOLS", "_READ_ONLY_COMMANDS", "read_only_call", "needs_approval"):
            exec(compile(ast.Module([n], []), path, "exec"), ns)
    _, noca, _ = until_worker_asks()
    call = noca.requests["r1"]["payload"]["approvals"][0]
    assert ns["needs_approval"](call["tool"], call["args"])
    assert ns["needs_approval"]("computer_action", {}) and not ns["needs_approval"]("computer", {})
