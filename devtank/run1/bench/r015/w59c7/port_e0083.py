"""Carry E0083's journaled worker answer and request re-announce into master/aurora_slice/core.py, cut from E0083's own file."""
import os
H = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(H, "../../r014/w97fb/master/aurora_slice/core.py")).read()
p = os.path.join(H, "master/aurora_slice/core.py"); s = open(p).read()
def cut(t, a, b): i = t.index(a); return t[i:t.index(b, i)]
def sub(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
# 1. a worker request made but not yet announced survives the kill
sub(cut(s, "        for i in [i for i in self.gate.pending if i not in self.board.announced]:\n", "        for i, x in list(self.doing.items()):"),
    cut(src, "        for jid, b in self.bridges.items():          # a worker request", "        for i, x in list(self.doing.items()):"))
# 2. the answer is in the Ledger before NOCA hears it
sub('        elif do == "send":\n', '        elif do == "worker":\n            self._run_worker(job, x, key)\n            return\n        elif do == "send":\n')
sub('            self.bridges[job.id].decide(item_id, approver, decision="approve")\n            self._drop(item_id)\n            self._after_worker(job)\n',
    '            if not perm.may_approve(approver, d["owner"], d["effect"], d["desktop"]):\n                raise perm.Refused("this person may not decide it")\n            self._answer_worker(item_id, d, approver, "approve")\n')
sub('                self.bridges[job.id].decide(item_id, approver, decision="deny")\n                self._drop(item_id)\n                self._after_worker(job)\n',
    '                self._answer_worker(item_id, d, approver, "deny")\n')
sub("    @operation\n    def deny(", cut(src, "    # ---- a person's answer to a worker's own request", "    @operation\n    def deny(") + "    @operation\n    def deny(")
open(p, "w").write(s)
