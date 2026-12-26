"""One command: python3 -m aurora_slice   (standard library only). Exit 0 only if the job is Done."""
import json, sys
from aurora_contracts import permissions as perm
from .core import Slice
from .mocks import MOCKED

def story(out=print):
    s = Slice()
    lena = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))
    ask = "Send the Line 3 findings to Plant leads"
    out("ASK    %s types: %s" % (lena.id, ask))
    job = s.ask(ask, lena)
    out("JOB    %s is %s" % (job.id, job.state))
    while s.decide:
        item_id, d = next(iter(s.decide.items()))
        out("DECIDE %s holds %s (%s); job is %s; messages sent: %d"
            % (item_id, d["title"], d["item"]["effect"], job.state, len(s.buzz_mock.log)))
        s.approve(item_id, lena)
    out("CHECK  " + "; ".join(s.evidence.get(job.id, ["not reached"])))
    out("JOB    %s is %s; ledger of %d entries verifies: %s"
        % (job.id, job.state, len(s.ledger.events), s.ledger.check(s.ledger.head())))
    for m in MOCKED:
        out("MOCKED " + m)
    return s, job

if __name__ == "__main__":
    s, job = story()
    if "--events" in sys.argv:
        for e in s.ledger.events:
            print(json.dumps({"type": e["type"], "data": e["data"]}))
    sys.exit(0 if job.state == "done" and s.ledger.check() else 1)
