"""The assistant path: a person asks, starts, approves, and cancels by typing sentences.
A closed grammar stands in for the model. A sentence that approves must name what it approves, so a
repeated "yes" cannot release a send. Not understood means nothing changes.

    python3 -m aurora_slice.assistant STORY.json SENTENCES.txt [OUTBOX.txt]"""
import json, re, sys
from aurora_contracts import permissions as perm
from aurora_contracts.job import BadMove
from . import core, mocks

START = re.compile(r"^(?:yes,? )?(?:please )?start the worker$")
SEND = re.compile(r"^(?:yes,? )?(?:please )?send it to (?:the )?(.+)$")
CANCEL = re.compile(r"^(?:no,? )?(?:please )?cancel (?:the job|it)$")

def held(s):
    """What waits for a person, in words, with the sentence that would release it."""
    out = []
    for i, d in s.decide.items():
        how = ("send it to " + s.plan[d["job"]]["channel"].replace("-", " ")
               if d["item"]["effect"] == "send" else "start the worker")
        out.append('%s %s. To allow it, type "%s".' % (i, d["title"].rstrip("."), how))
    return out

def say(s, text, p):
    """One typed sentence from a signed-in person. Returns the lines to show back."""
    perm.signed_in(p)
    t = " ".join(text.lower().split()).rstrip(".!")
    start, send = START.match(t), SEND.match(t)
    if core.ASK.match(" ".join(text.split())):
        job = s.ask(text, p)
        return ["%s is %s." % (job.id, job.state)] + held(s)
    if start or send:
        want = [i for i, d in s.decide.items()
                if (d["item"]["effect"] == "send") == bool(send)
                and (not send or s.plan[d["job"]]["channel"] == send[1].replace(" ", "-"))]
        if len(want) != 1:
            raise perm.Refused("%d held actions match that sentence" % len(want))
        job = s.approve(want[0], p)
        return ["%s approved. %s is %s." % (want[0], job.id, job.state)] + held(s)
    if CANCEL.match(t):
        live = [j for j in s.jobs.values() if j.state not in ("done", "failed", "cancelled")]
        if len(live) != 1:
            raise perm.Refused("%d jobs could be cancelled" % len(live))
        s.cancel(live[0].id, p)
        return ["%s is %s." % (live[0].id, live[0].state)]
    raise perm.Refused("I did not understand that sentence")

class DiskBuzz(mocks.MockBuzz):
    """MOCK Buzz that also appends each delivered message to a file."""
    def __init__(self, path):
        super().__init__()
        self.path = path
        open(path, "w").close()

    def as_signer(self, pubkey):
        real = super().as_signer(pubkey)
        def transport(req):
            reply = real(req)
            if "query" not in req:
                with open(self.path, "a") as f:
                    f.write(json.dumps({"channel": req["tags"], "content": req["content"]}) + "\n")
            return reply
        return transport

def main(story_path, sentences_path, outbox="outbox.txt", out=print):
    story = core.load_story(story_path)
    s = core.Slice(story=story, buzz=DiskBuzz(outbox))
    lena = perm.Principal("lena", "Member", desktops=frozenset({story["group"]["desktop"]}))
    r = story["record"]
    out("STORY  supplier %s, file %s, group %s" % (r["supplier"], story["file"], story["group"]["channel"]))
    seen = 0
    with open(sentences_path) as f:
        for text in filter(str.strip, f.read().splitlines()):
            out("TYPED  %s" % text)
            try:
                for line in say(s, text, lena):
                    out("REPLY  " + line)
            except (perm.Refused, BadMove) as e:
                out("REPLY  Refused: %s." % e)
            out("STATE  jobs %s; held %d; messages on disk %d; ledger %d entries, verifies %s"
                % ({j.id: j.state for j in s.jobs.values()}, len(s.decide),
                   sum(1 for _ in open(outbox)), len(s.ledger.events), s.ledger.check()))
            new = [e["type"] for e in s.ledger.events[seen:] if e["type"] != "admin.action"]
            seen = len(s.ledger.events)
            out("EVENTS " + (" > ".join(new) or "none"))
    for job_id, found in s.evidence.items():
        out("CHECK  %s: %s" % (job_id, "; ".join(found)))
    for line in open(outbox):
        out("SENT   " + json.loads(line)["content"])
    out("MOCKED " + "; ".join(mocks.MOCKED))
    return s

if __name__ == "__main__":
    s = main(*sys.argv[1:4])
    sys.exit(0 if s.jobs and all(j.state == "done" for j in s.jobs.values()) else 1)
