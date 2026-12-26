"""One command: python3 -m aurora_slice [--story FILE] [--ledger DIR] [--airgap] [--events] [--serve]
The person starts and approves by typing sentences. Exit 0 only if the job is Done and the Ledger verifies."""
import json, sys
from aurora_contracts import permissions as perm
from .core import load_story
from .restore import DurableSlice as Slice
from .ledger import check_folder
from .mocks import MOCKED

def person(story):
    p = story["person"]
    return perm.Principal(p["id"], p["role"], desktops=frozenset({story["desktop"]}))

def run(story, folder=None, airgap=False, out=print):
    s = Slice(story, folder)
    me = person(story)
    if airgap:
        owner = perm.Principal("olga", "Owner", clearance="restricted")
        out("SAY    olga: turn on air-gapped mode\n       %s" % s.say("turn on air-gapped mode", owner))
    if s.jobs:                                 # an earlier run in this folder: show where it stands
        out("RESTORED %s" % s.status())
    for sentence in () if s.jobs else (story["request"], "approve", "approve"):
        out("SAY    %s: %s\n       %s" % (me.id, sentence, s.say(sentence, me)))
    job = s.jobs["J1"]
    out("CHECK  " + "; ".join(s.board.evidence.get("J1", ["not reached"])))
    problems, entries = check_folder(s.folder, state=True)
    out("LEDGER %d entries in %s: %s" % (len(entries), s.folder, "VERIFIED" if not problems else problems))
    for m in MOCKED:
        out("MOCKED " + m)
    return s, job.state == "done" and not problems

def main(argv):
    opt = lambda name: argv[argv.index(name) + 1] if name in argv else None
    story = load_story(opt("--story"))
    if "--serve" in argv:
        from .server import make
        srv = make(8765, story, opt("--ledger"))
        t = srv.realm.token(story["person"]["id"], now=__import__("time").time())
        print("http://127.0.0.1:%d/?noboot  send the header 'Authorization: Bearer %s'" % (srv.server_port, t))
        srv.serve_forever()
    s, ok = run(story, opt("--ledger"), "--airgap" in argv)
    if "--events" in argv:
        for e in s.ledger.feed():
            print(json.dumps({"type": e["type"], "data": e["data"]}))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
