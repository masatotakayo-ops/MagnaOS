"""Run inside the slice service (smoke.sh does it, before the other live checks): the two access
changes (the Buzz group set-up and a budget change) are held by the gate, only a second admin's one
yes runs them (never the asker's own), people on the same desktop without the right role are refused, and the 80 percent
budget warning reaches the signed Ledger and Decide. PASS or FAIL per line; the last line is PROBE-END."""
import json, os, sys
sys.path[:0] = ["/app", "/app/deploy/staging"]
from live_check import STORY, buzz_live, call, check, core, need, say, state, story

SECOND = os.environ.get("AURORA_SECOND_PERSON") == "on"      # the setting the slice itself runs with
tally = {"refused": 0, "accepted": 0}
own = {"refused": 0, "accepted": 0, "accepted_own": 0}     # the asker's own yes, and the second admin's

def entries(d):
    with open("/data/%s/ledger.jsonl" % d) as f:
        return [json.loads(x) for x in f if x.strip()]

def told(d, act):
    return sum(e["type"] == "admin.action" and e["data"].get("act") == act for e in entries(d))

def relay_members(d):
    """What the relay itself holds for the desktop's group, asked by the workspace admin."""
    b = buzz_live.LiveBuzz(namespace=d)
    cid = b.channel(core.channel_of(story[d]["group"]))
    code, out = b.post("/query", [{"kinds": [39002], "#d": [cid]}], "ada")
    need(code == 200, ("relay", code, out))
    return sum(t[0] == "p" for e in out for t in e["tags"])

def decide(d, item, who, what):
    return call("/decide", who, {"id": item, "decision": what, "desktop": d})[0]

def refused(d, item, users):
    """Each user tries to approve and to deny: all refused, and the item and its effects are untouched."""
    before = state(d, "ada")
    for who in users:
        for what in ("approve", "deny"):
            code = decide(d, item, who, what)
            need(code in (403, 409), (who, what, item, "answered", code))
            tally["refused"] += 1
    after = state(d, "ada")
    same = [(s["open"], s["jobs"], s["sent"], s["budget"]) for s in (before, after)]
    need(same[0] == same[1], ("something moved", same))

def accept(d, item, who):
    code = decide(d, item, who, "approve")
    need(code == 200, (who, "approve", item, code))
    tally["accepted"] += 1
    need(decide(d, item, who, "approve") == 409, "the same yes was taken twice")

def second(d, item):
    """ada asked. With the setting off her own one yes runs it. With it on her yes is refused on both
    doors and nothing moves; then bo, the other admin, says yes."""
    need(call("/workspace", "ada")[1]["second_person"] is SECOND, "the slice does not run the setting it was given")
    if not SECOND:
        accept(d, item, "ada")
        own["accepted_own"] += 1
        return
    before = state(d, "ada")
    for code, out in (call("/decide", "ada", {"id": item, "decision": "approve", "desktop": d}),
                      say(d, "approve " + item, "ada")):
        need(code == 409 and "another admin or the owner" in out.get("error", ""), ("own yes", item, code, out))
        own["refused"] += 1
    after = state(d, "ada")
    need([(s["open"], s["sent"], s["budget"]) for s in (before, after)][0] ==
         (after["open"], after["sent"], after["budget"]), ("own yes moved something", item))
    accept(d, item, "bo")
    own["accepted"] += 1

def held(d, effect="access"):
    return [i for i, x in state(d, "ada")["decide"].items() if x["effect"] == effect and x["job"] is None]

def group():
    notes = []
    for d in STORY:
        for i in held(d):
            if not state(d, "ada")["decide"][i]["title"].startswith("Set up the group"):
                continue
            need(relay_members(d) == 0 and told(d, "setup_group") == 0, (d, "the group exists before a yes"))
            refused(d, i, ["lena", "mo", "vic"] if d == "plant" else ["pete"])
            need(relay_members(d) == 0 and told(d, "add_member") == 0, (d, "a refused try reached Buzz"))
            second(d, i)
            notes.append("%s: 0 members before, %d after one yes" % (d, relay_members(d)))
        need(told(d, "setup_group") == 1 and relay_members(d) >= 3, (d, told(d, "setup_group"), relay_members(d)))
    return "; ".join(notes) or "already set up by one approved change on each desktop"

def change(amount):
    """Ask for a plant budget, show that asking changed nothing, then approve it."""
    before = state("plant")["budget"]["limit"]
    code, out = call("/budget", "ada", {"amount": amount, "desktop": "plant"})
    need(code == 200 and out.get("held"), (code, out))
    need(state("plant")["budget"]["limit"] == before, "the budget changed before a yes")
    return out["held"]

def budget_gate():
    n = told("plant", "set")
    for who in ("lena", "mo", "vic"):
        need(call("/budget", who, {"amount": 9999, "desktop": "plant"})[0] in (403, 409), (who, "asked for a budget"))
    item = change(1000)
    refused("plant", item, ["lena", "mo", "vic"])
    need(told("plant", "set") == n, "a budget was recorded without a yes")
    second("plant", item)
    need(state("plant")["budget"]["limit"] == 1000 and told("plant", "set") == n + 1, state("plant")["budget"])
    return "held %s; 3 members and viewers cannot ask or decide; applied once after one yes of %s" % (item, "the second admin" if SECOND else "the asker")

def job_item():
    st = state("plant")
    need(len(st["open"]) == 1, st["open"])
    return st["open"][0]

def warn_and_roles():
    for i in list(state("plant")["open"]):
        need(decide("plant", i, "ada", "deny") == 200, "could not clear")
    seen = len(state("plant")["warnings"])
    spent = state("plant")["budget"]["spent"]
    second("plant", change((spent + 1) / 0.5))          # control: the next job reaches 50 percent
    need(say("plant", story["plant"]["request"])[0] == 200, "ask")
    accept("plant", job_item(), "lena")
    need(len(state("plant")["warnings"]) == seen and "warning" not in state("plant")["decide"][job_item()],
         "a warning at 50 percent")
    accept("plant", job_item(), "lena")
    spent = state("plant")["budget"]["spent"]
    limit = (spent + 1) / 0.8
    second("plant", change(limit))                      # the next job reaches 80 percent
    need(say("plant", story["plant"]["request"])[0] == 200, "ask")
    job = state("plant")["job"]["id"]
    refused("plant", job_item(), ["mo", "vic"])                # the start, asked by lena
    accept("plant", job_item(), "lena")
    st = state("plant")
    new = st["warnings"][seen:]
    item = job_item()
    signed = [e for e in entries("plant") if e["type"] == "budget.warn" and e["job"] == job]
    need(len(new) == 1 and len(signed) == 1 and signed[0].get("sig") and st["chain_ok"], (new, len(signed)))
    need(abs(new[0]["used"] - 0.8) < 1e-6, new)
    text = st["decide"][item].get("warning", "")
    need(text == "Budget warning: 80 percent used", st["decide"][item])
    refused("plant", item, ["mo", "vic"])                      # the send
    accept("plant", item, "ada")
    need(state("plant")["job"]["state"] == "done", state("plant")["job"])
    second("plant", change(1000))
    return "%s: desktop budget %.2f, spent %g, warn used=%.2f in the signed Ledger, Decide says '%s'" % (
        job, limit, spent + 1, new[0]["used"], text)

WHO = "the asker cannot approve, a second admin can" if SECOND else "the asking admin approves it (second-person rule off)"
check("Buzz group set-up is held; " + WHO, group)
check("a budget change is held; " + WHO, budget_gate)
check("80 percent warning, and same-desktop people without the right cannot decide", warn_and_roles)
print("COUNT refused=%(refused)d accepted=%(accepted)d" % tally)
print("COUNT second_person=" + ("on" if SECOND else "off"),
      "own_yes_refused=%(refused)d second_admin_accepted=%(accepted)d own_yes_accepted=%(accepted_own)d" % own)
print("PROBE-END")
