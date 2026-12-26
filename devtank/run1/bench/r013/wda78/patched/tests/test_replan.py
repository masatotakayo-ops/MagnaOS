"""A failed check puts the job in 'replan': never Done, recorded, shown, and a later good run finishes."""
import json, os, shutil, subprocess, threading, time
import pytest
from aurora_slice.core import Slice, load_story
from aurora_slice.__main__ import person
from aurora_slice.ledger import check_folder, replay
from aurora_slice.server import make

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def story_copy(tmp_path):
    d = str(tmp_path / "config")
    shutil.copytree(os.path.join(ROOT, "aurora_slice", "config"), d)
    return load_story(os.path.join(d, "story.json"))

def after_submit(job, fault):
    """Run fault right after the worker submits. Returns a list that says the fault was met."""
    orig, met = job.submit, []
    def submit(*a):
        orig(*a)
        if not met:
            fault(); met.append(1)
    job.submit = submit
    return met

def overwrite(path, text):
    with open(path, "w") as f:
        f.write(text)

FAULTS = {"deleted": os.remove, "not_json": lambda p: overwrite(p, ""), "no_fields": lambda p: overwrite(p, "{}"),
          "no_facts_listed": None, "group_unreadable": None}

@pytest.mark.parametrize("how", sorted(FAULTS))
def test_missing_evidence_means_replan_then_a_good_run_finishes(tmp_path, how):
    story = story_copy(tmp_path)
    path = os.path.join(story["folder"], story["file"])
    good, facts = open(path).read(), story["facts"]
    s = Slice(story); me = person(story)
    s.say(story["request"], me); s.say("approve", me)
    job, real = s.jobs["J1"], s.buzz_mock.as_signer
    def fault():
        if how == "no_facts_listed":
            story["facts"] = []
        elif how == "group_unreadable":
            def signer(who):
                def transport(req):
                    if "query" in req and who == "checker":
                        raise ConnectionError("cannot read the group")
                    return real(who)(req)
                return transport
            s.buzz_mock.as_signer = signer
        else:
            FAULTS[how](path)
    met = after_submit(job, fault)
    s.say("approve", me)
    assert met and job.state == "replan" and len(s.buzz_mock.log) == 1
    types = [e["type"] for e in s.ledger.feed()]
    assert "verify.fail" in types and "verify.pass" not in types
    assert replay(s.ledger.events)["jobJ1.state"] == "replan" and check_folder(s.folder, state=True)[0] == []
    (item,) = s.board.decide.values()
    assert item["kind"] == "replan" and item["state"] == "replan"
    assert "replan" in s.status()
    # the later good run: the evidence is back, a person approves the run and then the send
    overwrite(path, good); story["facts"] = facts; s.buzz_mock.as_signer = real
    s.say("approve", me)
    assert job.state == "held" and len(s.buzz_mock.log) == 1        # nothing sent without a second yes
    s.say("approve", me)
    assert job.state == "done" and len(s.buzz_mock.log) == 2 and s.board.decide == {}
    assert check_folder(s.folder, state=True)[0] == []

def failed(tmp_path):
    story = story_copy(tmp_path)
    s = Slice(story); me = person(story)
    s.say(story["request"], me); s.say("approve", me)
    path = os.path.join(story["folder"], story["file"])
    good = open(path).read()
    met = after_submit(s.jobs["J1"], lambda: os.remove(path))
    s.say("approve", me)
    assert met and s.jobs["J1"].state == "replan"
    return s, me, path, good

def test_running_again_while_the_source_is_still_gone_keeps_the_offer(tmp_path):
    s, me, path, good = failed(tmp_path)
    with pytest.raises(FileNotFoundError):
        s.say("approve", me)
    assert s.jobs["J1"].state == "replan" and [d["kind"] for d in s.board.decide.values()] == ["replan"]
    overwrite(path, good)
    s.say("approve", me); s.say("approve", me)
    assert s.jobs["J1"].state == "done"

def test_replan_can_be_denied_and_never_sends_again(tmp_path):
    s, me, _, _ = failed(tmp_path)
    s.say("deny", me)
    assert s.jobs["J1"].state == "cancelled" and len(s.buzz_mock.log) == 1 and s.board.decide == {}

def test_the_mockup_shows_replan_and_then_done(tmp_path):
    story = story_copy(tmp_path)
    path = os.path.join(story["folder"], story["file"])
    good = open(path).read()
    s = make(0, story)
    orig_ask, met = s.app.ask, []
    def ask(*a, **k):
        job = orig_ask(*a, **k)
        met.append(after_submit(job, lambda: os.remove(path)))
        return job
    s.app.ask = ask
    orig_fail = s.app._replan
    def replan(*a):
        orig_fail(*a)
        overwrite(path, good)          # someone restores the file while the job waits
    s.app._replan = replan
    threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        p = subprocess.run(["node", os.path.join(ROOT, "tests", "replan_check.js"), "http://127.0.0.1:%d" % s.server_port,
                            s.realm.token("lena", now=time.time()), story["request"]],
                           capture_output=True, text=True, timeout=120)
    finally:
        s.shutdown()
    assert p.returncode == 0, p.stderr
    out = json.loads(p.stdout)
    assert met and met[0] == [1]
    assert out["replan"] == {"column": "replan", "heading": "Replan", "decide": True}, out
    assert out["end"]["column"] == "done" and out["errors"] == []
