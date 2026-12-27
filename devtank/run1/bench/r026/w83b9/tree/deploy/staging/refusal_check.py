"""Run inside the slice service (smoke.sh does it): every refused approve or deny on the running stack
is one signed policy.block entry in that desktop's Ledger, naming the person, and nothing else moves.
Wrong people: a same-desktop Member who did not ask, a Viewer, and a person of the other desktop.
The last line is PROBE-END."""
import json, sys
sys.path[:0] = ["/app", "/app/deploy/staging"]
from live_check import USER, call, check, clear, need, say, start, state

def entries(d):                                        # the Ledger file, as the signer wrote it
    with open("/data/%s/ledger.jsonl" % d) as f:
        return [json.loads(x) for x in f if x.strip()]

WRONG = {"plant": ["mo", "vic", "pete"], "finance": ["lena", "vic"]}

def refusals(d):
    clear(d)
    job, item = start(d)
    same = lambda: [(s["open"], s["jobs"], s["sent"]) for s in (state(d),)][0]
    before, n = same(), 0
    for who in WRONG[d]:
        for decision, sentence in (("approve", "approve the start"), ("deny", "deny")):
            for door in ("decide", "say"):
                seen = len(entries(d))
                code = (call("/decide", who, {"id": item, "decision": decision, "desktop": d}) if door == "decide"
                        else say(d, sentence, who))[0]
                new = [e for e in entries(d)[seen:] if e["type"] == "policy.block"]
                need(code in (403, 409) and len(new) == 1, (who, door, decision, code, new))
                e = new[0]
                need(e["actor"] == who and e["sig"] and e["data"]["rule"].startswith(decision + " refused: "), e)
                n += 1
    need(same() == before and state(d)["chain_ok"], ("something moved", before, same()))
    need(call("/decide", "ada", {"id": item, "decision": "deny", "desktop": d})[0] == 200, "clear")
    return "%s: %d refused tries, %d signed refusals, nothing else moved" % (d, n, n)

if __name__ == "__main__":
    for d in USER:
        check("every refused try is in the signed Ledger on %s" % d, lambda: refusals(d))
    print("PROBE-END")
