"""A stopped job goes on once an admin raises the desktop budget; the raise outlives a restart."""
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import core
from aurora_slice.__main__ import person

def test_stopped_job_says_why_and_goes_on_after_an_admin_raises():
    story = dict(core.load_story(), cost=30, desktop_budget=20)
    s, me = core.Slice(story), person(story)
    boss = perm.Principal("olga", "Admin", desktops=frozenset({"plant"}))
    s.say(story["request"], me)
    assert "desktop budget: cost 30, left 20" in s.board.decide["D1"]["body"]
    for who in (me, perm.Principal("al", "Admin", desktops=frozenset({"finance"}))):
        with pytest.raises(perm.Refused):
            s.say("raise the budget to 60", who)
    with pytest.raises(perm.Refused):
        s.say("approve the start", me)
    s.say("raise the budget to 60", boss)
    assert s.board.decide["D1"]["body"] == ""
    again = core.Slice(story, s.folder)
    assert again.caps == {"plant": 60.0}
    again.say("approve the start", me)
    again.say("approve the send", me)
    assert again.jobs["J1"].state == "done" and len(again.buzz_mock.log) == 1
