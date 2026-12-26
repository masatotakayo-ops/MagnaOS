"""Same nine questions to two masters. python3 -B probe.py MASTER_DIR  (standard library only)"""
import sys
sys.path.insert(0, sys.argv[1])
from aurora_contracts import adapters as A, permissions as perm, events
from aurora_contracts.gate import Gate, Held
from aurora_contracts.settings import Settings
P, D = perm.Principal, frozenset({"plant"})
led = events.Ledger(*events.hmac_keys())
boss = P("mo", "Owner", clearance="restricted")
new = hasattr(perm, "Place")
places = {"general": perm.Place("plant"), "treasury": perm.Place("finance", "Finance: restricted")} if new else None

def buzz(p, args, **kw):
    sent = []
    ad = A.Buzz(sent.append, Gate(), led, **({"places": places} if new else {}))
    try:
        try:
            ad.call(p, "post", "plant", args, **kw)
        except Held as h:
            ad.call(p, "post", "plant", args, approval=ad.gate.approve(h.item["id"], boss), **kw)
    except perm.Refused:
        pass
    return bool(sent)

def did(f, *a, **k):
    try:
        return f(*a, **k) is not False
    except perm.Refused:
        return False

bot = P("b", "Member", kind="agent", owner="mo", desktops=D, clearance="confidential")
v = P("v", "Viewer", desktops=D, admin_of=D)
gst = P("g", "Guest", desktops=D, expires=4e9)
old_guest = P("g", "Guest", desktops=D, expires=1.0)
Q = [
 ("confidential-cleared agent posts to an open group", buzz(bot, {"channel": "general", "text": "x"})),
 ("member of Plant posts into the Finance restricted group, naming plant", buzz(P("m", "Member", desktops=D), {"channel": "treasury", "text": "x"})),
 ("viewer with delegated admin changes a desktop setting", did(Settings(led, {}, personal=True).set, "app.yield.thr", v, 90, "plant")),
 ("viewer with delegated admin grants access", did(perm.check, v, "access", "plant")),
 ("viewer with delegated admin approves a send", did(perm.may_approve, v, "x", "send", "plant")),
 ("guest reads internal classified data", did(perm.check, gst, "read", "plant", data_class="internal")),
 ("ended guest passes check with no clock given", did(perm.check, old_guest, "read", "plant")),
 ("ended guest changes a setting", did(Settings(led, {}, personal=True).set, "me.quiet", old_guest, True)),
 ("agent with Owner role writes on a desktop it is not on", did(perm.check, P("a", "Owner", kind="agent", owner="mo"), "write", "finance")),
]
for q, yes in Q:
    print("%-72s %s" % (q, "ALLOWED" if yes else "refused"))
print("allowed: %d of %d" % (sum(y for _, y in Q), len(Q)))
