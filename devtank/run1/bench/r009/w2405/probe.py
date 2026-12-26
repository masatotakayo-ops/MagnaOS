"""Run: python3 -B probe.py <master dir>. Each line is one action that must be refused; LEAK = it went through.
Uses only calls that exist in the E0047 master; where the new Group check exists it is used."""
import sys, inspect
sys.path.insert(0, sys.argv[1])
from aurora_contracts import permissions as perm, events, settings as S, adapters as A
from aurora_contracts.gate import Gate, Held
P, PLANT = perm.Principal, frozenset({"plant"})
NEW = hasattr(perm, "Group")

def led():
    return events.Ledger(*events.hmac_keys())

class Part:
    def read(self, k, w): return None
    def write(self, k, w, v): pass

def st():
    return S.Settings(led(), {o: Part() for o in S.OWNERS if o != "AURORA"}, personal=True)

def buzz(who, channel, desktop="plant", op="post", **kw):
    sent, gate, extra = [], Gate(), {}
    if NEW:
        groups = {"open": perm.Group("open", "plant", "open"), "board": perm.Group("board", "finance", "open"),
                  "secret": perm.Group("secret", "plant", "confidential", True, frozenset({"mo"}))}
        extra = {"groups": groups.get}
    ad = A.Buzz(lambda r: sent.append(r), gate, led(), **extra)
    args = {"channel": channel, "text": "Q3 numbers"}
    boss = P("olga", "Owner", clearance="restricted")
    try:
        ad.call(who, op, desktop, args, **kw)
    except Held as h:
        ad.call(who, op, desktop, args, approval=gate.approve(h.item["id"], boss), **kw)
    return sent

desk_key = "desk.plant.cloud"
me_key = next(k for k, s in sorted(S.CATALOG.items()) if s["scope"] == "me" and s["type"] == "bool" and s["owner"] == "AURORA")
ws_key = next(k for k, s in sorted(S.CATALOG.items()) if s["scope"] == "workspace" and s["type"] == "bool" and k not in S.FIXED)
guest = P("g", "Guest", desktops=PLANT, expires=4e9)
ended = P("g", "Guest", desktops=PLANT, expires=1.0)
bot = P("bot", "Member", kind="agent", owner="mo", desktops=PLANT)
cleared = P("bot2", "Member", kind="agent", owner="mo", desktops=PLANT, clearance="confidential")
vadm = P("v", "Viewer", desktops=PLANT, admin_of=PLANT)

def item():
    s = S.CATALOG[desk_key]
    return next((o for o in s.get("options", []) if o != s["default"]), s["default"] + "x")

CASES = [
    ("ended guest writes a canvas through the Buzz adapter", lambda: buzz(ended, "open", op="canvas", sources=[]) if NEW else buzz(ended, "open", op="canvas")),
    ("uninvited guest reads a confidential group",
     lambda: perm.check_group(guest, "read", perm.Group("secret", "plant", "confidential", True), "plant") if NEW else perm.check(guest, "read", "plant")),
    ("uncleared agent posts confidential text to an open group",
     lambda: buzz(bot, "open", sources=["confidential"]) if NEW else buzz(bot, "open")),
    ("cleared agent posts confidential text to an open group",
     lambda: buzz(cleared, "open", sources=["confidential"]) if NEW else buzz(cleared, "open")),
    ("agent posts to another desktop's group by naming its own desktop",
     lambda: buzz(bot, "board", sources=[]) if NEW else buzz(bot, "board")),
    ("Viewer changes a workspace setting", lambda: st().set(ws_key, P("v", "Viewer", desktops=PLANT), not S.CATALOG[ws_key]["default"])),
    ("Viewer named desktop admin changes a desktop setting", lambda: st().set(desk_key, vadm, item())),
    ("Viewer named desktop admin approves a payment",
     lambda: None if perm.may_approve(vadm, "mo", "pay", "plant") else (_ for _ in ()).throw(perm.Refused("no"))),
    ("ended guest changes a personal setting", lambda: st().set(me_key, ended, not S.CATALOG[me_key]["default"])),
]
leaks = 0
for name, fn in CASES:
    try:
        fn(); leaks += 1; print("LEAK    ", name)
    except perm.Refused as e:
        print("refused ", name, "--", e)
print("leaks: %d of %d" % (leaks, len(CASES)))
