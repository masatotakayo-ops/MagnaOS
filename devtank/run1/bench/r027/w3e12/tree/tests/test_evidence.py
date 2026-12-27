"""E0073: each way the evidence can vanish ends in Replan, never Done."""
import json, shutil, os
import pytest
from aurora_slice import core
from aurora_slice.__main__ import person
from test_slice import recorded

CONFIG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "aurora_slice", "config")

@pytest.mark.parametrize("fault", ["deleted", "emptied", "broken", "no-facts", "blank-facts"])
def test_vanished_evidence_means_replan(fault, tmp_path):
    shutil.copytree(CONFIG, tmp_path / "config")
    story = core.load_story(str(tmp_path / "config" / "story.json"))
    s, me = core.Slice(story), person(story)
    s.say(story["request"], me)
    s.say("approve the start", me)
    path = tmp_path / "config" / story["file"]
    if fault == "deleted":
        path.unlink()
    elif fault == "emptied":
        path.write_text("{}")
    elif fault == "broken":
        path.write_text("{")
    else:
        story["facts"] = [] if fault == "no-facts" else ["blank"]
        path.write_text(json.dumps(dict(json.loads(path.read_text()), blank=" ")))
    s.say("approve the send", me)
    assert s.jobs["J1"].state == "replan" and len(s.buzz_mock.log) == 1 and recorded(s)
    assert [e["type"] for e in s.ledger.feed() if e["type"].startswith("verify.")] == ["verify.fail"]

def test_a_group_that_cannot_be_read_back_is_replan(tmp_path):
    s = core.Slice(core.load_story())
    me = person(s.story)
    s.say(s.story["request"], me)
    s.say("approve the start", me)
    real = s.buzz
    def buzz(agent):
        a = real(agent)
        if agent.id == "checker":
            def down(*x, **k):
                raise ConnectionError("cannot read")
            a.call = down
        return a
    s.buzz = buzz
    s.say("approve the send", me)
    assert s.jobs["J1"].state == "replan" and recorded(s)
