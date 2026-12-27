"""One setting, off by default (open owner decision). On: an access change needs a second person."""
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import core, desktops

def test_off_by_default_the_asking_admin_approves(tmp_path):
    s = core.Slice(core.load_story(), str(tmp_path))
    s.approve(s.set_budget("plant", 5, admin("ada")), admin("ada"))
    assert s.caps == {"plant": 5.0}
    assert perm.may_approve(admin("ada"), "ada", "access", "plant")
    member = perm.Principal("mo", "Member", desktops=frozenset({"plant"}))
    assert not perm.may_approve(member, "mo", "access", "plant")     # off widens nothing for a member

def admin(name, desktop="plant"):
    return perm.Principal(name, "Admin", desktops=frozenset({desktop}))

def test_the_asker_cannot_approve_an_access_change(tmp_path):
    s = core.Slice(core.load_story(), str(tmp_path), second_person=True)
    ada, bo = admin("ada"), admin("bo")
    held = s.set_budget("plant", 5, ada)
    for yes in (lambda: s.approve(held, ada), lambda: s.say("approve " + held, ada, "plant")):
        with pytest.raises(perm.Refused, match="another admin or the owner"):
            yes()
    assert s.caps == {} and held in s.board.decide
    assert [e["actor"] for e in s.ledger.events if e["type"] == "policy.block"] == ["ada", "ada"]
    s.approve(held, bo)
    assert s.caps == {"plant": 5.0}

def test_the_asker_may_take_the_request_back(tmp_path):
    s = core.Slice(core.load_story(), str(tmp_path), second_person=True)
    held = s.set_budget("plant", 5, admin("ada"))
    s.deny(held, admin("ada"))
    assert s.caps == {} and held not in s.board.decide

def test_the_rule_for_each_role():
    may = lambda *a: perm.may_approve(*a, second_person=True)
    owner = perm.Principal("olga", "Owner")
    delegate = perm.Principal("lena", "Member", desktops=frozenset({"plant"}), admin_of=frozenset({"plant"}))
    mine = desktops.OWN + "abc"
    solo = perm.Principal("lena", "Member", desktops=frozenset({mine}), admin_of=frozenset({mine}))
    assert may(owner, "olga", "access", "plant")                     # the top of the workspace
    assert may(solo, "lena", "access", mine)                         # her own desktop, nobody else there
    assert not may(delegate, "lena", "access", "plant")
    assert not may(admin("ada"), "ada", "access", "plant")
    assert may(admin("bo"), "ada", "access", "plant")
    assert may(admin("ada"), "ada", "send", "plant")                 # sends are not changed by this rule
    assert not desktops.GROUP.fullmatch(mine) or desktops.reserved(mine)   # no realm group can claim the exemption
