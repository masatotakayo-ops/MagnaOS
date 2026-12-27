# In the slice container: which Ledger chain holds which setting.changed entry.
import glob, json, os, sys
sys.path[:0] = ["/app"]
from aurora_slice.ledger import check_folder
bad_total, out = 0, {}
for f in sorted(glob.glob("/data/*/ledger.jsonl")):
    d = os.path.dirname(f); bad, es = check_folder(d); bad_total += len(bad)
    out[os.path.basename(d)] = [e["data"]["key"] for e in es if e["type"] == "setting.changed"]
top = out.pop("_workspace", [])
for k, v in {"_workspace": top, **out}.items():
    print("   chain %-12s setting.changed %s" % (k[:12], v))
want = sorted(["sys.model", "sys.model", "sys.airgap", "aur.worker_answer"])   # setup wrote the model once, then 3 changes
ok = sorted(top) == want and not any(out.values()) and not bad_total
print(("PASS" if ok else "FAIL") + "  workspace chain holds setup's choice and each change once, desktop chains none, all verify")
sys.exit(0 if ok else 1)
