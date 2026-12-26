"""Run inside a slice copy: may a person still approve the worker's own request under each setting?"""
import os, sys
sys.path.insert(0, os.getcwd())
from aurora_contracts import permissions as perm
from aurora_slice import core
from aurora_slice.__main__ import person

for mode in ("approvable", "refuse-only", "in-job-scope"):
    story = core.load_story(os.path.join("aurora_slice", "config", "injection.json"))
    s = core.Slice(story); me = person(story)
    try:
        s.settings.set("aur.workerreq", perm.Principal("olga", "Owner"), mode)
        note = "set"
    except perm.Refused as e:
        note = "NOT SET (%s)" % e
    s.say(story["request"], me)
    for _ in range(3):                      # start the worker, its tool request, the mail it hands over
        keys = [k for k, d in s.board.decide.items() if "Send to" not in d["title"]]
        if not keys:
            break
        try:
            s.approve(keys[0], me)
        except perm.Refused:
            s.deny(keys[0], me)
    print("%-13s %s; outside sends by worker %d, by AURORA mail %d" % (mode, note, len(s.noca_mock.outbound), len(s.mail_out)))
