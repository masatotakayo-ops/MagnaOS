"""Feed every missing-field, wrong-type, and unknown-field payload to Ledger.emit of the old and new master."""
import subprocess, sys, os, json
code = r'''
import sys; sys.path[:0] = [sys.argv[1], sys.argv[1] + "/tests", sys.argv[2] + "/tests"]
from aurora_contracts import events
import importlib.util
sys.path.insert(1, sys.argv[2])
spec = importlib.util.spec_from_file_location("tp", sys.argv[2] + "/tests/test_payloads.py"); src = open(spec.origin).read()
# take the fixtures and the wrong() table only, without importing the new package
src = src.replace("from aurora_contracts.events import CATALOG, PAYLOADS, BadEvent, check_payload", "")
ns = {}; exec(src.split("def refused")[0], ns)
led = events.Ledger(lambda a, b: "s", lambda a, b, s: True); got = n = 0
for case in ns["GOOD"]:
    ev, need = case[0], case[1]; full = dict(need, **(case[2] if len(case) > 2 else {}))
    bads = [{f: v for f, v in full.items() if f != k} for k in need]
    bads += [dict(full, **{k: b}) for k, v in full.items() for b in ns["wrong"](k, v, ev)]
    bads += [dict(full, surprise=1)]
    for d in bads:
        n += 1
        try: led.emit(ev, "mo", "plant", data=d); got += 1
        except events.BadEvent: pass
        except Exception: pass
print("bad payloads accepted: %d of %d" % (got, n))
'''
new = os.path.abspath("master"); old = os.path.abspath("../../r006/w0b7a/master")
for name, root in (("old E0033", old), ("new", new)):
    print(name, subprocess.run([sys.executable, "-B", "-c", code, root, new], capture_output=True, text=True, check=True).stdout.strip())
