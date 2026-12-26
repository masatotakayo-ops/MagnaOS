"""Run inside the slice service (smoke.sh does it, before the other live checks): the two access
changes (the Buzz group set-up and a budget change) are held by the gate, only the right person's one
yes runs them, people on the same desktop without the right role are refused, and the 80 percent
budget warning reaches the signed Ledger and Decide. PASS or FAIL per line; the last line is PROBE-END."""
import json, os, sys
sys.path[:0] = ["/app", "/app/deploy/staging"]
from live_check import STORY, buzz_live, call, check, core, need, say, state, story

tally = {"refused": 0, "accepted": 0}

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
            accept(d, i, "ada")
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
    accept("plant", item, "ada")
    need(state("plant")["budget"]["limit"] == 1000 and told("plant", "set") == n + 1, state("plant")["budget"])
    return "held %s; 3 members and viewers cannot ask or decide; applied once after the admin's yes" % item

def job_item():
    st = state("plant")
    need(len(st["open"]) == 1, st["open"])
    return st["open"][0]

def warn_and_roles():
    for i in list(state("plant")["open"]):
        need(decide("plant", i, "ada", "deny") == 200, "could not clear")
    seen = len(state("plant")["warnings"])
    spent = state("plant")["budget"]["spent"]
    accept("plant", change((spent + 1) / 0.5), "ada")          # control: the next job reaches 50 percent
    need(say("plant", story["plant"]["request"])[0] == 200, "ask")
    accept("plant", job_item(), "lena")
    need(len(state("plant")["warnings"]) == seen and "warning" not in state("plant")["decide"][job_item()],
         "a warning at 50 percent")
    accept("plant", job_item(), "lena")
    spent = state("plant")["budget"]["spent"]
    limit = (spent + 1) / 0.8
    accept("plant", change(limit), "ada")                      # the next job reaches 80 percent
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
    accept("plant", change(1000), "ada")
    return "%s: desktop budget %.2f, spent %g, warn used=%.2f in the signed Ledger, Decide says '%s'" % (
        job, limit, spent + 1, new[0]["used"], text)

def refusals():
    """(actor, act, obj) of every refused decision in both signed Ledgers."""
    return [(e["actor"], e["data"]["act"], e["data"]["obj"]) for d in STORY for e in entries(d)
            if e["type"] == "admin.action" and e["data"].get("act") in core.REFUSED]

def all_on_record():
    want = tally["refused"] + tally["accepted"]        # every accept() also tries its spent yes again
    got = len(refusals()) - already
    need(got == want, ("refused tries", want, "Ledger entries", got))
    before, open_items = len(entries("plant")), state("plant")["open"]
    need(decide("plant", "D999", "pete", "approve") == 403, "the other desktop got in")
    need(call("/say", "pete", {"text": "deny D999", "desktop": "plant"})[0] == 403, "the other desktop got in")
    new = [e for e in entries("plant")[before:] if e["type"] == "admin.action"]
    need([(e["data"]["act"], e["data"]["obj"]) for e in new] == [("approve.refused", "D999"), ("deny.refused", "D999")]
         and len({e["actor"] for e in new}) == 1 and all(e.get("sig") for e in new), new)
    need(state("plant")["open"] == open_items and state("plant")["chain_ok"], "something moved")
    return "%d refused tries, %d entries; 2 more turned away at the door, both signed and named" % (want, got)

already = len(refusals())
check("Buzz group set-up is held and runs on one admin yes", group)
check("a budget change is held and runs on one admin yes", budget_gate)
check("80 percent warning, and same-desktop people without the right cannot decide", warn_and_roles)
check("every refused approve and deny is in a signed Ledger", all_on_record)
print("COUNT refused=%(refused)d accepted=%(accepted)d" % tally)
print("PROBE-END")
