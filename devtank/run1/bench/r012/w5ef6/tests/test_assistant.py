import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import assistant, core

P = frozenset({"plant"})
LENA = perm.Principal("lena", "Member", desktops=P)
STORIES = {"solderco": (3, "plant leads", "Solderco"), "delta": (5, "quality leads", "Delta Metals")}

def story(name):
    return core.load_story(core.DEFAULT.with_name(name + ".json"))

def opened(name="solderco"):
    line, group, _ = STORIES[name]
    s = core.Slice(story=story(name))
    assistant.say(s, "Send the Line %d findings to %s" % (line, group), LENA)
    return s, group

@pytest.mark.parametrize("name", STORIES)
def test_two_stories_run_to_done_by_sentences_only(name):
    s, group = opened(name)
    assistant.say(s, "start the worker", LENA)
    assert s.buzz_mock.log == []
    assistant.say(s, "send it to " + group, LENA)
    assert [j.state for j in s.jobs.values()] == ["done"] and len(s.buzz_mock.log) == 1
    assert STORIES[name][2] in s.buzz_mock.log[0]["content"]

@pytest.mark.parametrize("text", ["yes", "ok", "approve", "do it", "do not send it to plant leads",
                                  "send it to quality leads", "start the worker and send it to plant leads",
                                  "do not start the worker", "send it"])
@pytest.mark.parametrize("stage", ["start", "send"])
def test_a_sentence_that_does_not_name_the_held_action_releases_nothing(text, stage):
    s, _ = opened()
    if stage == "send":
        assistant.say(s, "start the worker", LENA)
    before = (list(s.decide), len(s.ledger.events), list(s.noca_mock.calls))
    with pytest.raises(perm.Refused):
        assistant.say(s, text, LENA)
    assert before == (list(s.decide), len(s.ledger.events), list(s.noca_mock.calls)) and not s.buzz_mock.log

def test_saying_start_twice_does_not_send():
    s, _ = opened()
    assistant.say(s, "start the worker", LENA)
    with pytest.raises(perm.Refused):
        assistant.say(s, "start the worker", LENA)
    assert s.buzz_mock.log == []

def test_who_may_not_approve_by_sentence():
    s, _ = opened()
    assistant.say(s, "start the worker", LENA)
    for who in (s.agent_for(LENA), perm.Principal("v", "Viewer", desktops=P),
                perm.Principal("omar", "Member", desktops=P)):
        with pytest.raises(perm.Refused):
            assistant.say(s, "send it to plant leads", who)
    assert len(s.decide) == 1 and s.buzz_mock.log == []

def test_two_held_sends_to_one_group_are_not_guessed():
    s, _ = opened()
    assistant.say(s, "start the worker", LENA)
    assistant.say(s, "Send the Line 3 findings to plant leads", LENA)
    assistant.say(s, "start the worker", LENA)
    with pytest.raises(perm.Refused):
        assistant.say(s, "send it to plant leads", LENA)
    assert s.buzz_mock.log == []

def test_cancel_by_sentence_sends_nothing():
    s, _ = opened()
    assistant.say(s, "start the worker", LENA)
    assistant.say(s, "cancel it", LENA)
    assert [j.state for j in s.jobs.values()] == ["cancelled"] and not s.decide and not s.buzz_mock.log

@pytest.mark.parametrize("field", ["supplier", "cause"])
def test_the_checker_follows_the_story_file(field):
    st = story("delta")
    st["message"] = st["message"].replace("{%s}" % field, "unknown")
    s = core.Slice(story=st)
    for t in ("Send the Line 5 findings to Quality leads", "start the worker", "send it to quality leads"):
        assistant.say(s, t, LENA)
    assert [j.state for j in s.jobs.values()] == ["running"]

def test_a_confidential_file_does_not_reach_an_internal_group():
    st = dict(story("delta"), **{"class": "confidential"})
    s = core.Slice(story=st)
    with pytest.raises(perm.Refused):
        assistant.say(s, "Send the Line 5 findings to Quality leads", perm.Principal("o", "Owner", clearance="restricted"))
    assert not s.jobs and not s.noca_mock.calls
