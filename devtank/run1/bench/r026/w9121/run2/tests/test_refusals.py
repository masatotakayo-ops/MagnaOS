"""A refused approve or deny is a signed Ledger entry (and nothing else moves). No Docker.
Live form: deploy/staging/refusal_check.py."""
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import core

PLANT = frozenset({"plant"})
NO = [perm.Principal("mara", "Member", desktops=PLANT), perm.Principal("vic", "Viewer", desktops=PLANT),
      perm.Principal("ina", "Admin", desktops=frozenset({"finance"}))]
LENA = perm.Principal("lena", "Member", desktops=PLANT)
PAUL = perm.Principal("paul", "Admin", desktops=PLANT)

def moved(app, job):
    return list(app.board.decide), job.state, len(app.buzz_mock.log)

def blocks(app, since):
    return [e for e in app.ledger.events[since:] if e["type"] == "policy.block"]

@pytest.mark.parametrize("plan", [("approve", "approve"), ("deny",), ("approve", "deny")])
def test_every_refused_try_is_one_signed_entry(tmp_path, plan):
    app = core.Slice(core.load_story(), str(tmp_path))
    job = app.ask(app.story["request"], LENA)
    for decision in plan:
        item, = app.board.decide
        kind = app.board.decide[item]["kind"]
        for p in NO:
            for act, call in (("approve", lambda: app.approve(item, p)), ("deny", lambda: app.deny(item, p)),
                              ("approve", lambda: app.say("approve the " + kind, p)),
                              ("deny", lambda: app.say("deny", p))):
                before, n = moved(app, job), len(app.ledger.events)
                with pytest.raises(perm.Refused):
                    call()
                e, = blocks(app, n)
                assert (e["actor"], e["data"]["id"], e["job"]) == (p.id, item, job.id) and e["sig"]
                assert e["data"]["rule"].startswith(act + " refused: ") and moved(app, job) == before
        getattr(app, decision)(item, PAUL)
    assert job.state == ("done" if plan == ("approve", "approve") else "cancelled") and app.ledger.check()

def test_a_spent_or_unnamed_item_is_recorded_and_a_stranger_is_not(tmp_path):
    app = core.Slice(core.load_story(), str(tmp_path))
    app.ask(app.story["request"], LENA)
    item, = app.board.decide
    app.approve(item, LENA)
    n = len(app.ledger.events)
    with pytest.raises(perm.Refused):
        app.approve(item, LENA)                      # the same yes twice
    with pytest.raises(perm.Refused):
        app.say("approve the start", LENA)           # names no open item
    assert [e["data"]["id"] for e in blocks(app, n)] == [item, "unnamed"]
    n = len(app.ledger.events)
    with pytest.raises(perm.Refused):
        app.approve(item, None)
    assert blocks(app, n) == []
    assert core.Slice(core.load_story(), str(tmp_path)).ledger.check()     # and a new process reads it
