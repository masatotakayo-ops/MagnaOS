"""Run inside the slice service against the real relay. A new AURORA group with an agent, through the
slice's Buzz adapter and safety gate: a private Buzz stream, agent as bot member. Not Buzz's 'group'
type (it refuses agents) and not a direct message (9 people at most)."""
import os, sys, tempfile, uuid
sys.path[:0] = ["/app", os.getcwd()]
from aurora_contracts import gate as gates, permissions as perm
from aurora_contracts.adapters.buzz import Buzz, plan_group
from aurora_slice import buzz_relay
from aurora_slice.ledger import WorkLedger

def run(say=lambda *a: None):
    relay = buzz_relay.RelayBuzz(os.environ["AURORA_BUZZ_URL"], os.environ["AURORA_BUZZ_SECRET"])
    tag = uuid.uuid4().hex[:8]                       # new keys each run, so a rerun starts clean
    lena = perm.Principal("lena-" + tag, "Member", desktops=frozenset({"plant"}), admin_of=frozenset({"plant"}))
    bot = perm.Principal("analyst-" + tag, "Member", kind="agent", owner=lena.id, desktops=lena.desktops)
    boss = perm.Principal("boss", "Owner")
    keys = {p.id: relay.pubkey(p.id) for p in (lena, bot)}
    gate, ledger, places = gates.Gate(), WorkLedger(tempfile.mkdtemp(prefix="buzz-check-")), {}
    people = {keys[p.id]: p for p in (lena, bot)}
    adapter = Buzz(relay.as_signer(lena.id), gate, ledger, places, people)
    channel = str(uuid.uuid4())

    def approved(a, p, op, args, **kw):
        try:
            return a.call(p, op, "plant", args, **kw), False
        except gates.Held as h:
            return a.call(p, op, "plant", args, approval=gate.approve(h.item["id"], boss), **kw), True

    plan = plan_group([(lena, keys[lena.id]), (bot, keys[bot.id])], "plant", name="Smoke " + tag, channel=channel)
    for op, args in plan:
        _, held = approved(adapter, lena, op, args)
        say("adapter", op, args.get("member_kind", args.get("type")), "held, then approved" if held else "allowed")
    agent_side = Buzz(relay.as_signer(bot.id), gate, ledger, adapter.places, people)
    text = "Smoke %s: the line 3 shipment is being chased." % tag
    reply, held = approved(agent_side, bot, "post", {"channel": channel, "text": text}, data_class="internal")
    say("agent post", reply["id"], "held, then approved" if held else "allowed")
    seen = agent_side.call(bot, "read_group", "plant", {"channel": channel})
    assert [(e["id"], e["pubkey"], e["content"]) for e in seen] == [(reply["id"], bot.id, text)], seen
    say("read back", seen[0]["id"], "signed by the agent's key")
    code, out = relay.http("outsider-" + tag, "/query", [{"kinds": [9], "#h": [channel]}])
    assert code != 200 or out == [], (code, out)
    say("outsider read", code, out)
    bad = relay.event(bot.id, 9, [["h", channel]], "forged")
    bad["content"] = "changed after signing"
    code, out = relay.http(bot.id, "/events", bad)
    assert code != 200, out
    say("changed event", code, out)
    return {"channel": channel, "event": reply["id"], "tag": tag}

def why(say=print):
    """The two Buzz objects not used, shown on the live relay."""
    relay = buzz_relay.RelayBuzz(os.environ["AURORA_BUZZ_URL"], os.environ["AURORA_BUZZ_SECRET"])
    tag = uuid.uuid4().hex[:8]
    owner, bot = "o-" + tag, "b-" + tag
    make = lambda h, kind, seen: relay.http(owner, "/events", relay.event(owner, 9007, [h, ["name", h[1][:8]],
        ["channel_type", kind], ["visibility", seen]], ""))
    add = lambda h, p, role: relay.http(owner, "/events", relay.event(owner, 9000, [h, ["p", p], ["role", role]], ""))
    g, s = ["h", str(uuid.uuid4())], ["h", str(uuid.uuid4())]
    say("make Buzz type group, private", *make(g, "group", "private"))
    say("make Buzz type group, open", *make(g, "group", "open"))
    say("add a bot to that group", *add(g, relay.pubkey(bot), "bot"))
    say("make a private stream", *make(s, "stream", "private"))
    say("add a bot to the stream", *add(s, relay.pubkey(bot), "bot"))
    say("add member by the name the plan carries ('aurora-service')", *add(s, "aurora-service", "admin"))
    say("direct message, 10 people", *relay.http(owner, "/events", relay.event(owner, 41010,
        [["p", relay.pubkey("p%d-%s" % (i, tag))] for i in range(9)], "")))

if __name__ == "__main__":
    r = run(print)
    why()
    print("PASS", r)
