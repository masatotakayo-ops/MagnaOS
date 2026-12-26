"""Run inside the slice service, before the other checks: the two set-up effects pass the safety gate.
On a fresh stack the Buzz group is only asked for. Prints PASS or FAIL lines, last line PROBE-END."""
import sys
sys.path[:0] = ["/app", "/app/deploy/staging"]
from aurora_slice import core
from live_check import STORY, USER, call, check, need, relay, state, approve, story

def members(d):
    buzz = relay(d)[2]
    cid = buzz.channel(core.channel_of(story[d]["group"]))
    code, out = buzz.post("/query", [{"kinds": [39002], "#d": [cid]}], USER[d])
    return sorted(t[1] for e in (out if code == 200 else []) for t in e["tags"] if t[0] == "p")

def of_kind(st, kind):
    return [i for i, x in st["decide"].items() if x["kind"] == kind]

def group(d):
    st = state(d, "ada")
    items = of_kind(st, "group")
    if not items:
        # a group on the relay proves nothing by itself: the Ledger must hold the yes that made it
        asked = {e["data"]["id"] for e in st["events"] if e["type"] == "decision.needed"
                 and "group" in e["data"].get("title", "")}
        yes = [e for e in st["events"] if e["type"] == "decision.done" and e["data"]["id"] in asked
               and e["data"]["outcome"] == "approved"]
        need(yes and len(members(d)) >= 5, ("no approval in the Ledger for this group", yes, len(members(d))))
        return "approved earlier by %s; %d members on the relay" % (yes[-1]["data"]["by"], len(members(d)))
    i, sent = items[0], st["entries"]
    need(members(d) == [], ("the group exists before approval", members(d)))
    other = USER["finance" if d == "plant" else "plant"]
    codes = [approve(d, i, USER[d])[0], approve(d, i, other)[0],
             call("/group", USER[d], {"desktop": d})[0]]
    need(codes == [409, 403, 409], ("who may approve", codes))
    need(members(d) == [] and i in state(d, "ada")["open"], "an unapproved attempt changed something")
    code, out = approve(d, i, "ada")
    need(code == 200, (code, out))
    again = approve(d, i, "ada")[0]
    got, st = members(d), state(d, "ada")
    done = [e for e in st["events"] if e["type"] == "decision.done" and e["data"]["id"] == i]
    calls = [e["data"]["act"] for e in st["events"] if e["type"] == "admin.action" and e["data"].get("cat") == "buzz"]
    need(again == 409 and len(got) == 5 and len(done) == 1 and st["chain_ok"], (again, got, len(done)))
    need(calls.count("add_member") == 4 and calls.count("create_group") == 1, calls)
    return "%s: 0 members while held, 3 attempts refused, approved once, then %d members, %d adapter calls in the Ledger, second yes %d" % (
        i, len(got), len(calls), again)

def budget_raise():
    d = "plant"
    need(call("/budget", "ada", {"amount": 0, "desktop": d})[0] == 200, "lower")
    limit = lambda: [e["data"]["obj"] for e in state(d)["events"]
                     if e["type"] == "admin.action" and e["data"].get("act") == "set"][-1]
    code, out = call("/budget", "ada", {"amount": 1000, "desktop": d})
    need(code == 200 and out["item"], (code, out))
    i = out["item"]
    need(limit() == "plant 0", ("changed while held", limit()))
    codes = [approve(d, i, "lena")[0], approve(d, i, "pete")[0],
             call("/budget", "lena", {"amount": 5000, "desktop": d})[0]]
    need(codes == [409, 403, 409] and limit() == "plant 0" and i in state(d)["open"], (codes, limit()))
    need(approve(d, i, "ada")[0] == 200, "admin approve")
    again = approve(d, i, "ada")[0]
    st = state(d)
    done = [e for e in st["events"] if e["type"] == "decision.done" and e["data"]["id"] == i
            and e["data"]["outcome"] == "approved"]
    need(limit() == "plant 1000" and again == 409 and len(done) >= 1 and st["chain_ok"], (limit(), again, len(done)))
    return "%s: still 0 while held and after 3 refused attempts, 1000 after one yes, second yes %d" % (i, again)

if __name__ == "__main__":
    for d in STORY:
        check("gate: the %s Buzz group is made only after an admin approves" % d, lambda d=d: group(d))
    check("gate: a budget raise changes nothing until approved, once", budget_raise)
    print("PROBE-END")
