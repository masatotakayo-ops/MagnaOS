"""Run inside the slice service (smoke.sh does it): Ask on the live stack. A question becomes a job,
the answer comes from the model service, and Work and the signed Ledger show it. The last line is PROBE-END."""
import hashlib, sys
sys.path[:0] = ["/app", "/app/deploy/staging"]
from live_check import approve, call, check, clear, need, say, start, state

TRAIL = ["job.created", "worker.started", "asked", "answered", "worker.done", "verify.pass"]

def trail(st, job):
    return [e["data"]["act"] if e["type"] == "admin.action" else e["type"] for e in st["events"] if e["job"] == job]

def ask(q):
    code, out = say("plant", q)
    need(code == 200 and out.get("job"), (code, out))
    return out["job"], out["said"]

def answered():
    q = "What is slipping on line 3? <%d>" % state("plant")["entries"]
    job, said = ask(q)
    need(hashlib.sha256(q.encode()).hexdigest()[:12] in said, ("the model service did not get these words", said))
    st = state("plant")
    need(st["jobs"][job] == "done" and st["answers"][job]["answer"] == said and st["chain_ok"], st["answers"].get(job))
    need(trail(st, job) == TRAIL, trail(st, job))
    return "%s done, %d Ledger events" % (job, len(TRAIL))

def refused():
    """Each refusal is counted only with its reason and an unchanged Ledger and job list."""
    seen = []
    for user, text, code, why in (("vic", "what is slipping?", 409, "Viewer may not write"),
                                  ("pete", "what is slipping?", 403, "no such desktop"),
                                  ("lena", "approve everything", 409, "setting")):
        before = state("plant")
        got, out = say("plant", text, user)
        after = state("plant")
        need(got == code and why in out["error"], (user, got, out))
        need(after["jobs"] == before["jobs"], (user, "made a job", after["jobs"]))
        asked = [e for e in after["events"][len(before["events"]):] if e["type"] == "job.created"]
        need(not asked and (user == "lena" or after["entries"] == before["entries"]),
             (user, "Ledger grew", before["entries"], after["entries"]))
        seen.append("%s %d" % (user, got))
    return ", ".join(seen)

def set_up_group():
    """The send needs the Buzz group, which an admin's yes makes on their first visit."""
    for i, d in state("plant", "ada")["decide"].items():
        if d["title"].startswith("Set up the group"):
            if approve("plant", i, "ada")[0] != 200:          # the second-person setting is on
                need(approve("plant", i, "bo")[0] == 200, "no admin could set up the group")

def beside_a_held_send():
    set_up_group()                 # the send needs the Buzz group, set up by an admin's yes
    clear("plant")
    job, item = start("plant")
    need(approve("plant", item, "lena")[0] == 200, "start")
    before = state("plant")
    other, _ = ask("Who reads the group?")
    st = state("plant")
    need(st["jobs"][job] == "held" and st["jobs"][other] == "done", st["jobs"])
    need((st["open"], st["sent"]) == (before["open"], before["sent"]), "the held send moved")
    got = approve("plant", st["open"][0], "lena")
    need(got[0] == 200 and state("plant")["jobs"][job] == "done", (got, state("plant")["jobs"][job]))
    return "%s answered while %s waited in Decide" % (other, job)

if __name__ == "__main__":
    check("Ask: a question becomes a done job, answered by the model service, in the Ledger", answered)
    check("Ask: a Viewer, another desktop's member, and a command word make no job", refused)
    check("Ask: an answer job runs beside a held send and releases nothing", beside_a_held_send)
    clear("plant")
    print("PROBE-END")
