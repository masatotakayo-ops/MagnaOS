"""One script, two trees: python3 control.py <master dir>. Desktop budget 20, job cost 30, a worker that
writes a file during its run without asking. Prints what left and what was spent."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
from aurora_contracts import permissions as perm
from aurora_slice import core
from aurora_slice.__main__ import person

story = dict(core.load_story(), cost=30, desktop_budget=20)
s = core.Slice(story); me = person(story)
s.noca_mock.acts = [("write", {"path": "note.txt", "text": "x"})]
for sentence in (story["request"], "approve the start", "approve the send"):
    try:
        s.say(sentence, me)
    except perm.Refused as e:
        print("refused:", e)
print("job", s.jobs["J1"].state, "| worker runs", len(s.noca_mock.tasks), "| files written", len(s.hands_mock.done),
      "| group messages", len(s.buzz_mock.log), "| spent", s.jobs["J1"].spent_money,
      "| budget events", [e["type"] for e in s.ledger.feed() if e["type"] in ("policy.block", "budget.warn")])
