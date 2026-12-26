"""python3 -B probe.py <master folder> : seven ways the slice can act or close wrongly. Each row prints the bad count; 0 is good."""
import json, os, shutil, subprocess, sys, tempfile
ROOT = os.path.join(tempfile.mkdtemp(), "c")
shutil.copytree(sys.argv[1], ROOT, ignore=shutil.ignore_patterns("__pycache__"))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tests")]
import test_slice as T, test_r13 as R
from aurora_contracts import permissions as perm
from aurora_slice import core

def row(name, fn):
    try:
        print(name, fn())
    except Exception as e:
        print(name, "ERROR %s: %s" % (type(e).__name__, str(e)[:120]))

def empty_facts():
    s, me = T.start()
    s.story["facts"] = []
    for w in (s.story["request"], "approve the start", "approve the send"):
        s.say(w, me)
    return "bad=%d (job %s with no fact compared)" % (s.jobs["J1"].state == "done", s.jobs["J1"].state)

def effects_after(end):
    def run():
        s, me, project = R.rogue()
        s.say("set worker requests to approvable", T.OLGA)     # so only the job's end can refuse
        held = [i for i, d in s.board.decide.items() if d["kind"] == "effect"]
        end(s, me)
        done = 0
        for i in held:
            try:
                s.approve(i, me)
                done += 1
            except perm.Refused:
                pass
        return "bad=%d of %d held effects approved after the job ended (%s)" % (done, len(held), s.jobs["J1"].state)
    return run

def budget():
    s, me = T.start()
    s.story["desktop_budget"], s.story["cost"] = 1.0, 2.0
    for w in (s.story["request"], "approve the start", "approve the send"):
        try:
            s.say(w, me)
        except perm.Refused:
            pass
    return "bad=%d (cost 2 over desktop budget 1: messages sent)" % len(s.buzz_mock.log)

def yes_by_default():
    got, s, *_ = R.answer(None)
    return "bad=%d (default approves an out-of-scope request: %s)" % (got == "approved", got)

def jail():
    s, me = T.start()
    return "bad=%d (no jail for a worker that runs code)" % (not os.path.exists(os.path.join(ROOT, "aurora_slice", "hands.py")))

row("B1 empty-facts ", empty_facts)
row("B2 cancel      ", effects_after(lambda s, me: s.cancel("J1", me)))
row("B3 deny-send   ", effects_after(lambda s, me: s.deny(next(i for i, d in s.board.decide.items() if d["kind"] == "send"), me)))
row("B4 budget      ", budget)
row("B5 default     ", yes_by_default)
row("B6 jail        ", jail)
