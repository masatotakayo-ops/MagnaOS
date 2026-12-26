"""Desktops come from the realm: any name, plus one personal desktop each. No names in the code."""
import json, os, threading

import pytest

from aurora_contracts import permissions as perm
from aurora_slice import desktops

def who(uid, role="Member", *groups, **k):
    return perm.Principal(uid, role, desktops=frozenset(groups), **k)

LENA, PETE, ADA = who("lena", "Member", "plant"), who("pete", "Member", "finance"), who("ada", "Admin", "plant", "finance")
OLGA, QUINN, VIC = who("olga", "Owner"), who("quinn", "Member", "quality"), who("vic", "Viewer", "plant")

def approve_all(app, approver):
    for _ in range(4):
        for i in list(app.board.decide):
            app.approve(i, approver)

def start(desks, p, d):
    here, _d, app, lock = desks.open(p, d)
    with lock:
        app.say(app.story["request"], here, d)
    return here, app

def test_the_list_is_the_realm_groups_plus_one_personal():
    assert desktops.listed(LENA) == ["plant", "~lena"]
    assert desktops.listed(who("x", "Member", "b", "a", "~pete", "../up", "Two Words")) == ["a", "b", "~x"]
    assert desktops.listed(VIC) == ["plant"]                     # a Viewer has no personal desktop
    assert desktops.listed(who("../../etc", "Member")) == []     # an id that is no folder name

def test_three_jobs_on_three_desktops_wait_at_once_and_stay_apart(tmp_path):
    desks = desktops.Desktops(str(tmp_path), group=None)
    asked = [(LENA, "plant"), (PETE, "finance"), (LENA, "~lena")]
    ran = {d: start(desks, p, d) for p, d in asked}
    assert sorted(os.listdir(tmp_path)) == ["finance", "plant", "~lena"]
    assert all(len(app.board.decide) == 1 and len(app.jobs) == 1 for _p, app in ran.values())   # all open at once
    for d, (_p, app) in ran.items():
        assert {e["desktop"] for e in app.ledger.events} <= {d, "workspace"}
    for d, (here, app) in ran.items():
        approve_all(app, here)
        assert app.jobs["J1"].state == "done", (d, app.jobs["J1"].state)

@pytest.mark.parametrize("p", [PETE, ADA, OLGA, who("mo", "Member", "plant", "~lena"),
                               who("z", "Member", admin_of=frozenset({"~lena"}))])
def test_nobody_else_opens_a_personal_desktop_not_even_an_owner(tmp_path, p):
    desks = desktops.Desktops(str(tmp_path), group=None)
    desks.open(LENA, "~lena")
    with pytest.raises(perm.Refused, match="only for its own person"):
        desks.open(p, "~lena")

def test_the_person_is_admin_on_their_own_desktop_only(tmp_path):
    desks = desktops.Desktops(str(tmp_path), group=None)
    here, _d, app, _l = desks.open(LENA, "~lena")
    app.approve(app.set_budget("~lena", 500, here), here)
    assert app.caps == {"~lena": 500.0} and here.role == "Member"      # delegated, not a workspace Admin
    there, _d, plant, _l = desks.open(LENA, "plant")
    with pytest.raises(perm.Refused, match="may not access"):
        plant.set_budget("plant", 500, there)

def test_a_fourth_group_needs_no_change_and_nobody_can_invent_one(tmp_path):
    desks = desktops.Desktops(str(tmp_path), group=None)
    with pytest.raises(perm.Refused, match="not on desktop quality"):
        desks.open(LENA, "quality")
    with pytest.raises(perm.Refused, match="no such desktop"):
        desks.open(OLGA, "quality")
    here, app = start(desks, QUINN, "quality")
    approve_all(app, here)
    assert app.jobs["J1"].state == "done" and app.story["group"] == "Quality leads"
    assert desks.open(OLGA, "quality")[2] is app
    for bad in ("../plant", "Plant", "", "a" * 40):
        with pytest.raises(perm.Refused):
            desks.open(who("e", "Owner"), bad)

def test_after_a_restart_each_desktop_and_its_held_job_come_back(tmp_path):
    desks = desktops.Desktops(str(tmp_path), group=None)
    for p, d in [(LENA, "plant"), (LENA, "~lena"), (QUINN, "quality")]:
        start(desks, p, d)
    again = desktops.Desktops(str(tmp_path), group=None)
    assert sorted(again.apps) == ["plant", "quality", "~lena"]
    for p, d in [(LENA, "plant"), (LENA, "~lena"), (QUINN, "quality")]:
        here, _d, app, _l = again.open(p, d)
        approve_all(app, here)
        assert app.jobs["J1"].state == "done"

def test_the_shipped_stories_are_unchanged_so_old_ledgers_open(tmp_path):
    from aurora_slice import core
    core.Slice(core.load_story(), str(tmp_path / "plant"))            # as E0105 made it
    desks = desktops.Desktops(str(tmp_path), group=None)
    assert desks.open(LENA, "plant")[2].story["person"]["id"] == "lena"

def test_the_group_of_a_personal_desktop_is_held_for_its_person(tmp_path):
    from aurora_slice import buzz_live, core, mocks

    class Buzz(mocks.MockBuzz):              # the two naming calls LiveBuzz has and the mock lacks
        channel = buzz_live.LiveBuzz.channel
        namespace = "~lena"

        def pubkey(self, who):
            return who

    def build(story, folder):
        app = core.Slice(story, folder)
        app.buzz_mock = Buzz()
        return app

    desks = desktops.Desktops(str(tmp_path), build)
    here, _d, app, _l = desks.open(LENA, "~lena")
    (item, d), = app.board.decide.items()
    assert d["effect"] == "access" and d["title"] == "Set up the group My notes in Buzz with 3 members"
    with pytest.raises(perm.Refused):
        app.approve(item, ADA)
    app.approve(item, here)
    assert not app.board.decide

def test_a_team_view_carries_no_personal_name_into_the_engine():
    p = who("mo", "Member", "plant", "~lena", admin_of=frozenset({"~lena"}))
    here = desktops.view(p, "plant")
    assert here.desktops == {"plant"} and here.admin_of == frozenset()
