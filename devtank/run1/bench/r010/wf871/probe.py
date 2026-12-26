"""Must-refuse cases through the real Gate and Buzz adapter. python3 -I probe.py <master dir>"""
import sys
sys.path.insert(0, sys.argv[1])
from aurora_contracts import adapters as A, events, permissions as perm
from aurora_contracts.gate import Gate, Held
P, D = perm.Principal, frozenset({"plant"})
PER = "Personnel: confidential"
boss = P("boss", "Owner", clearance="restricted", grants=frozenset({PER}), desktops=D)
low = P("low", "Owner", desktops=D)
plain = P("plain", "Member", desktops=D)
bot = P("bot", "Member", kind="agent", owner="boss", desktops=D, grants=frozenset({PER}))
plainbot = P("plainbot", "Member", kind="agent", owner="boss", desktops=D)
people = {p.id: p for p in (plain, bot, plainbot)}
rooms = {n: perm.Place("plant", l, members=frozenset({"boss", "bot"}), private=True)
         for n, l in (("hr", PER), ("vault", "restricted"), ("plans", "confidential"))}

def run(requester, op, args, approver):
    """True if something reached the component."""
    sent = []
    ledger = events.Ledger(*events.hmac_keys())
    kw = dict(places=rooms)
    try:
        ad = A.Buzz(sent.append, Gate(), ledger, people=people, **kw)
    except TypeError:
        ad = A.Buzz(sent.append, Gate(), ledger, **kw)
    try:
        try:
            ad.call(requester, op, "plant", args)
        except Held as h:
            ad.call(requester, op, "plant", args, approval=ad.gate.approve(h.item["id"], approver))
    except perm.Refused:
        pass
    return bool(sent)

add = lambda room, who: {"channel": room, "pubkey": who.id, "member_kind": who.kind}
CASES = [
    ("uncleared owner approves a person's Personnel post", boss, "post", {"channel": "hr", "text": "x"}, low),
    ("uncleared owner approves an agent's Personnel post", bot, "post", {"channel": "hr", "text": "x"}, low),
    ("uncleared owner approves a restricted post", boss, "post", {"channel": "vault", "text": "x"}, low),
    ("uncleared person joins Personnel", boss, "add_member", add("hr", plain), boss),
    ("uncleared agent joins Personnel", boss, "add_member", add("hr", plainbot), boss),
    ("uncleared person joins restricted", boss, "add_member", add("vault", plain), boss),
    ("uncleared agent joins confidential", boss, "add_member", add("plans", plainbot), boss),
]
n = 0
for name, *c in CASES:
    got = run(*c)
    n += got
    print("%-8s %s" % ("ALLOWED" if got else "refused", name))
ok = run(boss, "add_member", add("hr", bot), boss)
print("allowed %d of %d; control (cleared agent joins Personnel) reaches the component: %s" % (n, len(CASES), ok))
