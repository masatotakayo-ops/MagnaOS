"""Run from a slice root: what happens when the checker's evidence goes away after the worker submits."""
import json, os, shutil, sys, tempfile
sys.path.insert(0, os.getcwd()); sys.dont_write_bytecode = True
from aurora_slice.core import Slice, load_story
from aurora_slice.__main__ import person

def go(name, fault=None, facts=None):
    d = tempfile.mkdtemp(); shutil.copytree("aurora_slice/config", d + "/c")
    story = load_story(d + "/c/story.json")
    if facts is not None: story["facts"] = facts
    s = Slice(story); me = person(story)
    s.say(story["request"], me); s.say("approve", me)
    job = s.jobs["J1"]; orig = job.submit; met = []
    def submit(*a):
        orig(*a)
        if fault: fault(os.path.join(story["folder"], story["file"])); met.append(1)
    job.submit = submit
    try: s.say("approve", me); err = "none"
    except Exception as e: err = type(e).__name__
    print("%-22s state=%-9s sent=%d open=%d error=%s fault_met=%s | %s" % (name, job.state, len(s.buzz_mock.log),
          len(s.board.decide), err, bool(met), s.ledger.feed()[-1]["type"]))

go("source deleted", os.remove)
go("source emptied {}", lambda p: open(p, "w").write("{}"))
go("source not JSON", lambda p: open(p, "w").write(""))
go("source facts changed", lambda p: open(p, "w").write('{"item":"x","line":9,"days_late":99,"emails":[]}'))
go("facts list empty", facts=[])
