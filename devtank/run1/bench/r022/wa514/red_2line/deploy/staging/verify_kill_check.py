"""Run inside the slice service by deploy/verify_kill_check.sh: the slice dies after the send is
submitted and before the Checker read it back, and Buzz is stopped when it comes back.
  hold           leave a plant job held at its send; prints ITEM and RELAY <messages on the relay>
  kill <item>    (slice service stopped) lena approves; the process exits 9 at the read-back
  down           Buzz stopped, service up: the desktop answers 503 twice, nothing is half open
  back <count>   Buzz back: the job is done, one new message, and the desktop takes a new job"""
import os, sys, time
sys.path[:0] = ["/app", "/app/deploy/staging"]
from live_check import approve, call, check, clear, core, need, relay, say, start, state, story, token
from outage_check import held_send, on_relay

def hold():
    state("plant", "ada")          # an admin's first visit holds the group set-up, on a fresh stack
    st = state("plant")
    for i in st["open"]:
        if st["decide"][i]["job"] is None and st["decide"][i]["title"].startswith("Set up the group"):
            need(approve("plant", i, "bo")[0] == 200, "group set-up")    # bo: works with the setting on or off
    clear("plant")
    job, item = start("plant")
    need(approve("plant", item, "lena")[0] == 200, "start")
    item = held_send(state("plant"))
    print("ITEM %s\nRELAY %d" % (item, on_relay()))
    return "%s is held at its send" % job

def kill(item):
    from aurora_contracts import identity
    from aurora_slice import desktops, workspace
    import keycloak, slice_service
    p = identity.authenticate(token("lena"), keycloak.keys()[1], keycloak.ISSUER, keycloak.AUDIENCE, time.time())
    p, d = desktops.resolve(p, "plant")
    top = workspace.Workspace(slice_service.DATA)       # one workspace chain: an engine needs its holder
    app, lock = desktops.Desktops(slice_service.DATA, lambda k, s, f: slice_service.load(k, s, f, top)).get(d)
    def die(self, *a):
        print("DIES job %s, relay %d" % (next(reversed(self.jobs.values())).state, on_relay()), flush=True)
        os._exit(9)
    core.Slice.verify = die
    app.approve(item, p)

def wait():
    for _ in range(60):
        try:
            return call("/state?desktop=nowhere", "lena")
        except OSError:
            time.sleep(1)
    raise AssertionError("the service did not answer")

def down():
    wait()
    seen = []
    for _ in range(2):
        code, st = call("/state?desktop=plant", "lena")
        seen.append(code if code != 200 else "200 job %s, %d open" % (st["job"]["state"], len(st["open"])))
    need(seen == [503, 503], seen)
    return "the desktop answered 503, 503"

def back(before):
    code, st = call("/state?desktop=plant", "lena")
    need(code == 200, (code, st))
    need(st["job"]["state"] == "done" and not st["open"] and st["chain_ok"],
         ("job", st["job"]["id"], st["job"]["state"], "open", st["open"]))
    need(on_relay() == before + 1, ("relay messages", before, on_relay()))
    return "%s done; the relay went from %d to %d" % (st["job"]["id"], before, before + 1)

def again():
    code, out = say("plant", story["plant"]["request"])
    need(code == 200, (code, out))
    clear("plant")
    return "a new job was accepted, 200"

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "hold":
        check("a job is held at its send", hold)
    elif mode == "kill":
        kill(sys.argv[2])
    elif mode == "down":
        check("died before the read-back, Buzz stopped: the desktop waits", down)
    else:
        check("Buzz back: the job finishes with exactly one message", lambda: back(int(sys.argv[2])))
        check("the desktop is free for the next job", again)
    print("PROBE-END")
