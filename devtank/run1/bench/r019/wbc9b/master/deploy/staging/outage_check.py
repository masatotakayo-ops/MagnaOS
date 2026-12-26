"""Run inside the slice service; deploy/outage_check.sh stops and starts the Buzz container between
the modes. Every check line is PASS or FAIL; the last line is PROBE-END.
  hold            one Plant job held at its send; prints CTX for the next mode
  during          Buzz is stopped: two approvals get 503 and the job is held again each time
  still           the slice was restarted while Buzz is stopped: the job is still held
  after           Buzz is back: one yes, the message is on the relay exactly once more
  lost            own engine, real relay, injected fault: the relay stores, the reply is lost"""
import json, os, sys, tempfile, time
sys.path[:0] = ["/app", "/app/deploy/staging"]
from live_check import STORY, approve, buzz_live, call, check, clear, core, need, relay, start, state, story
from aurora_contracts import permissions as perm
from aurora_slice import mocks

TEXT = story["plant"]["message"].format(supplier="SolderCo", item="solder paste", line=3, days_late=4)

def on_relay():
    agent, events, _ = relay("plant")
    return sum(e["pubkey"] == agent and e["content"] == TEXT for e in events)

def held_item():
    st = state("plant")
    mine = [i for i in st["open"] if st["decide"][i]["job"]]
    need(st["job"]["state"] == "held" and len(mine) == 1 and st["chain_ok"], (st["job"], st["open"]))
    return mine[0], st

def setup():
    for d in STORY:
        st = state(d, "ada")
        for i in st["open"]:
            if st["decide"][i]["job"] is None and st["decide"][i]["title"].startswith("Set up the group"):
                need(approve(d, i, "ada")[0] == 200, "group set-up")

def hold():
    setup()
    clear("plant")
    job, item = start("plant")
    need(approve("plant", item, "lena")[0] == 200, "start")
    item, st = held_item()
    ctx = {"job": job, "item": item, "relay": on_relay(), "entries": st["entries"]}
    print("CTX " + json.dumps(ctx))
    return "%s held at its send as %s, %d such message(s) on the relay" % (job, item, ctx["relay"])

def during(ctx):
    items, codes = [ctx["item"]], []
    for _ in range(2):
        code, out = approve("plant", items[-1], "lena")
        codes.append(code)
        need(code == 503, ("want 503", code, out, state("plant")["job"], state("plant")["open"]))
        item, st = held_item()
        need(st["job"]["id"] == ctx["job"] and item not in items, ("no new Decide item", item, items))
        items.append(item)
    title = st["decide"][items[-1]]["title"]
    need("Buzz did not answer" in title, title)
    need(st["entries"] > ctx["entries"], "nothing in the Ledger")
    print("CTX " + json.dumps(dict(ctx, item=items[-1])))
    return "approvals got %s; held again as %s; title: %s" % (codes, items[1:], title[:60])

def still(ctx):
    item, st = held_item()
    need(st["job"]["id"] == ctx["job"], st["job"])
    print("CTX " + json.dumps(dict(ctx, item=item)))
    return "after a slice restart with Buzz stopped, %s is held with item %s" % (ctx["job"], item)

def after(ctx):
    item, _ = held_item()
    before = on_relay()
    need(before == ctx["relay"], ("something reached the relay during the outage", before, ctx["relay"]))
    code, out = approve("plant", item, "lena")
    need(code == 200, (code, out))
    st = state("plant")
    need(st["job"]["state"] == "done" and st["chain_ok"], st["job"])
    need(approve("plant", item, "lena")[0] == 409, "the same yes was taken twice")
    now = on_relay()
    need(now == before + 1, ("messages on the relay", before, now))
    return "%s done, relay %d -> %d, second yes 409" % (ctx["job"], before, now)

def lost(which):
    """which: 'reply' loses the answer to the post; 'gone' cuts every call after the post."""
    import slice_service
    ns = "probe-%s-%d" % (which, time.time())
    mocks.MockBuzz = lambda: buzz_live.LiveBuzz(namespace=ns)
    s = core.Slice(core.load_story(), tempfile.mkdtemp())
    slice_service.make_group(s)
    admin = perm.Principal("ada", "Admin", desktops=frozenset({"plant"}))
    for i in list(s.board.decide):
        s.approve(i, admin)
    me = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))
    s.say(s.story["request"], me)
    s.say("approve the start", me)
    real, armed, posted = s.buzz_mock.post, [True], []
    def flaky(path, payload, who):
        if which == "gone" and armed and posted:
            raise ConnectionError("injected: Buzz is gone")
        out = real(path, payload, who)                 # the relay really takes it
        if path == "/events" and payload["kind"] == 9:
            posted.append(payload["id"])
        if which == "reply" and armed and posted and path == "/events":
            armed.clear()
            raise ConnectionError("injected: the reply is lost")
        return out
    s.buzz_mock.post = flaky
    try:
        s.say("approve the send", me)
        said = "no error"
    except ConnectionError:
        said = "ConnectionError"
    armed.clear()
    state_then = s.jobs["J1"].state
    if state_then == "held":
        s.say("approve the send", me)
    _, out = real("/query", [{"#h": [s.buzz_mock.channel("plant-leads")], "kinds": [9]}], "lena")
    seen = (said, state_then, s.jobs["J1"].state, len(out), len(posted))
    need(seen == ("ConnectionError", "held", "done", 1, 1), ("(raised, then, now, on relay, posts)", seen))
    return "raised, held, approved again, done; 1 message on the relay, 1 post"

if __name__ == "__main__":
    mode, ctx = sys.argv[1], json.loads(os.environ.get("CTX") or "null")
    if mode == "hold":
        check("a job is held at its send", hold)
    elif mode == "during":
        check("Buzz stopped: an approval holds the send again with a Decide item", lambda: during(ctx))
    elif mode == "still":
        check("slice restarted during the outage: it starts and the job is still held", lambda: still(ctx))
    elif mode == "after":
        check("Buzz back: the send completes exactly once", lambda: after(ctx))
    else:
        for w in ("reply", "gone"):
            check("live relay, %s after the post: never posted twice" % w, lambda: lost(w))
    print("PROBE-END")
