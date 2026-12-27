import json, os, urllib.error
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import core, desktops

def person(name="lena", role="Member", groups=("plant",), **kw):
    return perm.Principal(name, role, desktops=frozenset(groups), **kw)

def open_desktops(tmp_path):
    return desktops.Desktops(str(tmp_path), lambda d, story, folder: core.Slice(story, folder))

def start(app, p, desktop):
    app.ask(app.story["request"], p, desktop)
    app.approve(next(iter(app.board.decide)), p)          # start -> the send is now held

def test_three_desktops_hold_jobs_at_once_and_a_fourth_needs_no_code(tmp_path):
    boards = open_desktops(tmp_path)
    who = [(person(), None), (person("pete", groups=("finance",)), None), (person(), "personal"),
           (person("quinn", groups=("quality",)), None)]              # named nowhere in the code
    open_ = []
    for p, asked in who:
        seen, key = desktops.resolve(p, asked)
        app, _ = boards.get(key)
        start(app, seen, key)
        open_.append((app, seen, key))
    assert len({k for _, _, k in open_}) == 4 and all(len(a.board.decide) == 1 for a, _, _ in open_)
    for app, seen, key in open_:
        app.approve(next(iter(app.board.decide)), seen)
        assert [j.state for j in app.jobs.values()] == ["done"] and app.ledger.check()
        assert {e["desktop"] for e in app.ledger.feed()} <= {key, "workspace"}
    assert boards.saved() == sorted(k for _, _, k in open_)      # what a restart opens again

def test_no_realm_group_or_role_opens_another_persons_desktop():
    own = desktops.personal_key(person())
    for p in (person("pete", groups=("finance",)), person("olga", "Owner", ()),
              person("eve", groups=(own, "plant")), person("eve", admin_of=frozenset({own}))):
        with pytest.raises(perm.Refused):
            desktops.resolve(p, own, known=(own,))
    eve, key = desktops.resolve(person("eve", groups=("personal", own, "../x", "plant-night", "plant")), "personal")
    assert key == desktops.personal_key(eve) != own and eve.desktops == {"plant", key}
    assert desktops.group_desktops(person(groups=("personal", own, "../x", "plant-night", "plant"))) == ["plant"]
    for p in (person("vic", "Viewer"), person("g", "Guest", expires=9e12),
              person("bot", kind="agent", owner="lena")):
        with pytest.raises(perm.Refused):
            desktops.resolve(p, "personal")

def test_the_person_is_the_admin_of_their_own_desktop_only(tmp_path):
    boards = open_desktops(tmp_path)
    lena, key = desktops.resolve(person(), "personal")
    app, _ = boards.get(key)
    item = app.set_budget(key, 50, lena)                     # an access change: a Member may not on plant
    app.approve(item, lena)
    assert app.caps[key] == 50
    plant, _ = desktops.resolve(person(), "plant")
    with pytest.raises(perm.Refused):
        boards.get("plant")[0].set_budget("plant", 50, plant)

@pytest.mark.parametrize("lands", [False, True])
def test_a_relay_that_is_gone_holds_the_send_again_and_sends_once(tmp_path, lands):
    """lands: the relay stored the message but the answer was lost. Either way: exactly one message."""
    app, _ = open_desktops(tmp_path).get("plant")
    start(app, person(), "plant")
    real, gone = app.buzz_mock.as_signer, {"on": True}

    def signer(who):
        send = real(who)

        def transport(req):
            if gone["on"]:
                if lands and "query" not in req:
                    send(req)
                    raise urllib.error.URLError("answer lost")
                if not lands:
                    raise urllib.error.URLError("connection refused")     # not a ConnectionError
            return send(req)
        return transport
    app.buzz_mock.as_signer = signer
    with pytest.raises(OSError):
        app.approve(next(iter(app.board.decide)), person())
    job = app.jobs["J1"]
    assert job.state == "held" and [d["kind"] for d in app.board.decide.values()] == ["send"]
    assert len(app.buzz_mock.log) == int(lands) and not app.doing
    gone["on"] = False
    app.approve(next(iter(app.board.decide)), person())
    assert job.state == "done" and len(app.buzz_mock.log) == 1 and not app.board.decide
