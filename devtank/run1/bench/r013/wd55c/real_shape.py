"""The scope rule on the request real NOCA 0807956 printed (E0072's record). cwd = a repaired copy."""
import json, sys
from aurora_slice.worker_answer import why_not
calls = json.load(open(sys.argv[1]))["requests"][0]["payload"]["approvals"]
exact = [{"tool": c["tool"], "args": c["args"]} for c in calls]
for mode in ("approvable", "refuse-only", "in-scope"):
    print(mode, "| empty scope:", why_not(mode, calls, []), "| exact call listed:", why_not(mode, calls, exact))
assert why_not("in-scope", calls, exact) is None and why_not("in-scope", calls, []) and why_not("refuse-only", calls, exact)
