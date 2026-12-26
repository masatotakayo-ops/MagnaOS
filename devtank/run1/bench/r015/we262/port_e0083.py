"""Carry E0083's reject-recovery fix into the master: the answer to a worker's request is in the Ledger
before NOCA hears it, and a request made but not announced survives a restart. python3 port_e0083.py <master> <E0083 master>"""
import sys
p, q = sys.argv[1] + "/aurora_slice/core.py", sys.argv[2] + "/aurora_slice/core.py"
s, t = open(p).read(), open(q).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
def cut(text, start, end):
    i = text.index(start); return text[i:text.index(end, i)]
rep('''        for i in [i for i in self.gate.pending if i not in self.board.announced]:
''', cut(t, "        for jid, b in self.bridges.items():          # a worker request made", "            del self.gate.pending[i]"))
rep('''        elif do == "send":''', '''        elif do == "worker":
            self._run_worker(job, x, key)
            return
        elif do == "send":''')
rep('''            self.bridges[job.id].decide(item_id, approver, decision="approve")
            self._drop(item_id)
            self._after_worker(job)
''', '''            if not perm.may_approve(approver, d["owner"], d["effect"], d["desktop"]):
                raise perm.Refused("this person may not decide it")
            self._answer_worker(item_id, d, approver, "approve")
''')
rep('''                self.bridges[job.id].decide(item_id, approver, decision="deny")
                self._drop(item_id)
                self._after_worker(job)
''', '''                self._answer_worker(item_id, d, approver, "deny")
''')
rep('''    @operation
    def deny(self, item_id, approver):''', cut(t, "    # ---- a person's answer to a worker's own request", "    @operation\n    def deny(") + '''    @operation
    def deny(self, item_id, approver):''')
open(p, "w").write(s)
