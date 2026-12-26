"""Run the new cases on the previous master (E0047, bench/r008/w7e85/master)."""
import sys; sys.path.insert(0, sys.argv[1])
from aurora_contracts import events, permissions as perm, adapters as A
from aurora_contracts.gate import Gate, Held
from aurora_contracts.settings import Settings
led = events.Ledger(*events.hmac_keys()); mo = perm.Principal("mo", "Member"); olga = perm.Principal("olga", "Owner")
s = Settings(led, {}, personal=True)
try: s.set("me.quietFrom", mo, 5000); print("quietFrom=5000 accepted:", s.get("me.quietFrom", mo))
except perm.Refused as e: print("quietFrom=5000 refused", e)
s.set("me.quiet", mo, True); print("recorded source:", led.events[-1]["data"]["src"], "| history fields:", len(s.history[-1]))
sent = []; ad = A.Buzz(lambda r: sent.append(r), Gate(), led)
ad.call(olga, "create_group", "plant", {"name": "Restricted", "type": "stream"})
print("create_group tags:", sent[-1]["tags"])
args = {"channel": "c", "pubkey": "bot", "member_kind": "agent"}
try: ad.call(olga, "add_member", "plant", args)
except Held as h: ad.call(olga, "add_member", "plant", args, approval=ad.gate.approve(h.item["id"], olga))
print("agent add names a signer:", "signer" in sent[-1])
