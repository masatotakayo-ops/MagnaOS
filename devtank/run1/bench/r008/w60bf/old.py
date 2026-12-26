"""python3 -B old.py : the new refusal cases against round 7's RS256 check (E0042, w5753/front.py)."""
import sys, json, tempfile, os
here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here + "/master", here + "/master/tests"]
import importlib.util
import test_identity as T
from aurora_contracts import permissions as perm, events, gate, adapters as A
spec = importlib.util.spec_from_file_location("aurora_contracts.oldfront", here + "/../../r007/w5753/master/aurora_contracts/front.py")
old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
keys = {"k1": T.REALM[:1] + (65537,)}
acc = []
for why, tok in sorted(T.BAD.items()):
    try:
        p = old.verify_token(tok, keys, T.ISS, T.AUD, T.NOW)
        acc.append(why); print("ACCEPTED  %-32s role=%s clearance=%s desktops=%s" % (why, p.role, p.clearance, sorted(p.desktops)))
    except perm.Refused:
        pass
    except BaseException as e:
        acc.append(why); print("CRASHED   %-32s %s" % (why, type(e).__name__))
print("old check: %d of %d cases not refused cleanly" % (len(acc), len(T.BAD)))
# A guest whose end date has passed, through an adapter with each front.
for name, verify in (("old", lambda t: old.verify_token(t, keys, T.ISS, T.AUD, T.NOW)), ("new", T.verify)):
    sent = []
    av = A.AgentVerse(lambda r: sent.append(r["method"]), gate.Gate(), events.Ledger(*events.hmac_keys()), lambda n: tempfile.gettempdir())
    try:
        av.call(verify(T.token("Guest", aurora_guest_until=T.NOW - 1)), "write_file", "plant", {"name": "p", "path": "a-new-file", "content": "x"})
    except perm.Refused as e:
        print(name, "refused:", e)
    print(name, "front, ended guest write_file, requests sent:", sent)
