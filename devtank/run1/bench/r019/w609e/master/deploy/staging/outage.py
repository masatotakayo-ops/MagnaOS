"""The inside half of deploy/outage_check.sh. arm: hold one send on each desktop and note what the
relay holds. down D: approve D's send twice while Buzz cannot answer. up D: approve once more.
The last line is PROBE-END."""
import json, sys, time
sys.path[:0] = ["/app", "/app/deploy/staging"]
from live_check import USER, approve, check, clear, need, relay, start, state

NOTE = "/tmp/outage.json"

def on_relay(d):
    """Messages of the agent in the desktop's group, as the person reads them from the relay."""
    agent, events, _ = relay(d)
    return sum(e["pubkey"] == agent for e in events)

def note(d=None, **k):
    try:
        with open(NOTE) as f:
            all_ = json.load(f)
    except OSError:
        all_ = {}
    if d:
        all_.setdefault(d, {}).update(k)
        with open(NOTE, "w") as f:
            json.dump(all_, f)
    return all_

def arm():
    for d in USER:
        clear(d)
        job, item = start(d)
        need(approve(d, item, USER[d])[0] == 200, "start")
        item, = state(d)["open"]
        note(d, job=job, item=item, relay=on_relay(d), sent=state(d)["sent"])
    return "one send held on each desktop: %s" % note()

def down(d):
    was, seen = note()[d], []
    item = was["item"]
    for _ in range(2):
        t = time.time()
        code, out = approve(d, item, USER[d])
        st = state(d)
        need(code == 503 and "held again" in out.get("error", ""), (code, out))
        need(st["job"]["state"] == "held" and st["job"]["id"] == was["job"], st["job"])
        new, = st["open"]
        need(new != item and st["decide"][new].get("note", "").startswith("Buzz could not be reached"),
             st["decide"][new])
        need(st["sent"] == was["sent"] and st["chain_ok"], (st["sent"], st["chain_ok"]))
        seen.append("503 after %.0f s, %s held as %s" % (time.time() - t, was["job"], new))
        item = new
    note(d, item=item)
    return "; ".join(seen)

def up(d):
    was = note()[d]
    st = state(d)
    need(st["open"] == [was["item"]] and st["job"]["state"] == "held", ("the held send is gone", st["open"], st["job"]))
    need(on_relay(d) == was["relay"], ("sent while down", on_relay(d), was["relay"]))
    code, out = approve(d, was["item"], USER[d])
    st = state(d)
    need(code == 200 and st["job"]["state"] == "done" and not st["open"], (code, out, st["job"], st["open"]))
    need(approve(d, was["item"], USER[d])[0] == 409, "the same yes was taken twice")
    need(on_relay(d) == was["relay"] + 1 and st["sent"] == was["sent"] + 1 and st["chain_ok"],
         (on_relay(d), was["relay"], st["sent"], was["sent"]))
    return "%s done; relay messages %d then %d: exactly one new" % (was["job"], was["relay"], on_relay(d))

if __name__ == "__main__":
    mode, d = sys.argv[1], (sys.argv[2:] or [None])[0]
    check("sends held before the outage" if mode == "arm" else "%s with Buzz %s" % (d, mode),
          arm if mode == "arm" else lambda: {"down": down, "up": up}[mode](d))
    print("PROBE-END")
