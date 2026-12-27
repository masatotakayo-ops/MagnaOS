"""Run the story in its own process and die with os._exit at one point; or (point 'go') restore and finish.
python3 kill_at.py FOLDER POINT"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aurora_slice import core
from aurora_slice.__main__ import person
from aurora_slice.ledger import WorkLedger

folder, point = sys.argv[1], sys.argv[2]
story = core.load_story()
me = person(story)

def die_after(etype, nth=1):
    real, seen = WorkLedger.emit, []
    def emit(self, t, *a, **k):
        e = real(self, t, *a, **k)
        seen.append(t)
        if t == etype and seen.count(t) == nth:
            os._exit(9)
        return e
    WorkLedger.emit = emit

POINTS = {"queued": ("job.created", 1), "held-at-start": ("decision.needed", 1), "start-approved": ("decision.done", 1),
          "running": ("worker.started", 1), "held-at-send": ("decision.needed", 2), "send-approved": ("decision.done", 2),
          "verifying": ("worker.done", 1)}
s = None
if point.startswith("line:"):           # die right after the nth line of the ledger reaches the disk
    real_append, count = WorkLedger._append, []
    def _append(self, e):
        real_append(self, e)
        count.append(1)
        if len(count) == int(point[5:]):
            os._exit(9)
    WorkLedger._append = _append
if point in POINTS:
    die_after(*POINTS[point])
s = core.Slice(story, folder)
if point == "sent-unrecorded":          # the group has the message; AURORA dies before writing anything more
    signer = s.buzz_mock.as_signer
    def as_signer(who):
        t = signer(who)
        def transport(req):
            out = t(req)
            if "query" not in req:
                os._exit(9)
            return out
        return transport
    s.buzz_mock.as_signer = as_signer

if point == "held-unshown":             # the gate holds the send; AURORA dies before showing it
    show = s._show
    def _show(item, job, title, kind, *a, **k):
        if kind == "send":
            os._exit(9)
        show(item, job, title, kind, *a, **k)
    s._show = _show
if point == "head-behind":              # the line is on disk, the head record not yet
    real_replace = os.replace
    def replace(a, b):
        if s.ledger.events[-1]["type"] == "decision.needed":
            os._exit(9)
        real_replace(a, b)
    os.replace = replace

def step():
    """Say whatever the current state calls for, and nothing twice."""
    if not s.jobs:
        s.say(story["request"], me)
    kinds = [d["kind"] for d in s.board.decide.values()]
    if "start" in kinds:
        s.say("approve the start", me)
    elif "send" in kinds:
        s.say("approve the send", me)

for _ in range(4):
    step()
events = s.ledger.feed()
print(s.jobs["J1"].state, len(s.buzz_mock.log), sum(e["type"] == "decision.needed" for e in events),
      sum(e["type"] == "decision.done" for e in events), len(s.jobs))
