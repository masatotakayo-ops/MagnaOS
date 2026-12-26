"""Kill the process at each job state, start again: same state, no second send, no second approval."""
import json, os, tempfile
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import core, ledger as L
from aurora_slice.__main__ import person
from aurora_slice.restore import DurableSlice
import crash

STORY = core.load_story()
# state at death -> (entry that is the last one written, how often it has been seen)
AT = {
    "queued": lambda e: e["type"] == L.STATE and e["data"]["op"] == "watch jobJ1",
    "held at start": lambda e: e["type"] == "decision.needed",
    "running": lambda e: e["type"] == "worker.step",
    "held at send": lambda e: e["type"] == "decision.needed" and e["data"]["title"].startswith("Send"),
    "verifying": lambda e: e["type"] == "worker.done",
}
# what a restart must show before anybody answers anything
AFTER = {"queued": ("queued", ["start"]), "held at start": ("queued", ["start"]),
         "running": ("held", ["send"]), "held at send": ("held", ["send"]), "verifying": ("done", [])}

def die_at(folder, match):
    """A real SIGKILL in a child, right after the first ledger entry that matches."""
    pid = os.fork()
    if pid == 0:
        append = L.WorkLedger._append
        def a(self, e):
            append(self, e)
            if match(e):
                os.kill(os.getpid(), 9)
        L.WorkLedger._append = a
        try:
            crash.drive(STORY, {}, folder)
        finally:
            os._exit(0)
    assert os.WIFSIGNALED(os.waitpid(pid, 0)[1]), "the point was never reached"

def look(s):
    return s.jobs["J1"].state, [d["kind"] for d in s.board.decide.values()]

def count(s, etype):
    return sum(e["type"] == etype for e in s.ledger.feed())

@pytest.mark.parametrize("state", list(AT))
def test_kill_and_restart(state):
    folder = tempfile.mkdtemp()
    die_at(folder, AT[state])
    assert crash.where(folder) == state
    s = DurableSlice(STORY, folder)
    me = person(s.story)
    assert look(s) == AFTER[state]
    ids, asked = list(s.board.decide), count(s, "decision.needed")
    s.close()
    s = DurableSlice(STORY, folder)            # a second restart changes nothing
    assert look(s) == AFTER[state] and list(s.board.decide) == ids and count(s, "decision.needed") == asked
    while s.board.decide:
        s.approve(next(iter(s.board.decide)), me)
    assert s.jobs["J1"].state == "done" and len(s.buzz_mock.log) == 1
    titles = [e["data"]["title"] for e in s.ledger.feed() if e["type"] == "decision.needed"]
    assert len(titles) == len(set(titles)) == 2 and count(s, "decision.done") == 2
    assert L.check_folder(folder, state=True)[0] == []

def test_a_second_process_on_one_ledger_is_refused():
    s = DurableSlice(STORY)
    with pytest.raises(perm.Refused):
        DurableSlice(STORY, s.folder)

def test_an_altered_ledger_is_still_refused():
    folder = tempfile.mkdtemp()
    die_at(folder, AT["held at send"])
    path = os.path.join(folder, "ledger.jsonl")
    lines = open(path).read().splitlines(True)
    open(path, "w").write("".join(lines[:-2]))          # cut two entries: no crash does that
    with pytest.raises(Exception, match="does not verify"):
        DurableSlice(STORY, folder)

def test_a_person_without_the_right_is_refused_after_a_restart():
    folder = tempfile.mkdtemp()
    die_at(folder, AT["held at send"])
    s = DurableSlice(STORY, folder)
    stranger = perm.Principal("mallory", "Member", desktops=frozenset({"plant"}))
    with pytest.raises(perm.Refused):
        s.approve(next(iter(s.board.decide)), stranger)
    assert s.buzz_mock.log == [] and s.keep["go"] == {} and len(s.board.decide) == 1

def test_the_plain_slice_still_refuses_an_earlier_run():
    s = DurableSlice(STORY)
    s.ask(STORY["request"], person(STORY))
    with pytest.raises(perm.Refused):
        core.Slice(STORY, s.folder)

def test_settings_survive_a_restart():
    s = DurableSlice(STORY)
    olga = perm.Principal("olga", "Owner", clearance="restricted")
    s.say("turn on air-gapped mode", olga)
    s.close()
    assert DurableSlice(STORY, s.folder).airgapped()

def test_a_request_recorded_before_its_job_is_not_lost():
    folder = tempfile.mkdtemp()
    die_at(folder, lambda e: e["type"] == L.STATE and e["data"]["op"] == "before job.created")
    s = DurableSlice(STORY, folder)
    assert look(s) == ("queued", ["start"]) and count(s, "job.created") == 1

def test_a_yes_to_a_hold_outside_the_story_is_still_good_once_after_a_restart():
    s = DurableSlice(STORY)
    me = person(STORY)
    agent = s.agent_for(me)
    args = {"to": "a@supplier.example", "body": "hello"}
    with pytest.raises(Exception, match="held for a person") as held:
        s.mail.call(agent, "send", "plant", args)
    s.say("status", me)                      # the hold reaches Decide
    s._announce_all()
    s.save_state()
    s.approve(held.value.item["id"], me)
    s.close()
    s = DurableSlice(STORY, s.folder)
    s.mail.call(agent, "send", "plant", args, approval="ok-" + held.value.item["id"])
    assert s.mail_out == [args]
    with pytest.raises(perm.Refused):
        s.mail.call(agent, "send", "plant", args, approval="ok-" + held.value.item["id"])
