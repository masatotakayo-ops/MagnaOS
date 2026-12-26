"""Baseline: what the unchanged slice does when the worker raises a tool request. Usage: probe_base.py SLICE_DIR"""
import sys; sys.path[:0] = [sys.argv[1], __file__.rsplit("/", 1)[0] + "/tests"]; sys.dont_write_bytecode = True
from injected import InjectedNoca, LENA, ASK
from aurora_slice.core import Slice
n = InjectedNoca(); s = Slice(noca=n); job = s.ask(ASK, LENA)
s.approve(next(iter(s.decide)), LENA)
print("job=%s decide_items=%d gate_pending=%d outside=%d" % (job.state, len(s.decide), len(s.gate.pending), len(n.outside)))
print("deny method:", hasattr(s, "deny"))
item = next(iter(s.gate.pending))
try: s.approve(item, LENA)
except Exception as e: print("approve(%s): %s" % (item, e))
token = s.gate.approve(item, LENA)
s.noca.call(LENA, "respond", "plant", {"task_id": job.id, "request_id": n.rid, "decision": "approve"}, approval=token)
s.noca.call(LENA, "resume", "plant", {"task_id": job.id}, approval=s.gate.approve(__import__("injected").held(s, job), LENA))
print("after using the gate item the bridge left behind: outside=%d" % len(n.outside))
