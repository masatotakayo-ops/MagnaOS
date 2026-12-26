"""Apply the budget change to a copy of the E0074 master: python3 edit.py <master dir>"""
import os, sys
root = sys.argv[1]
def sub(path, old, new):
    p = os.path.join(root, path); s = open(p).read()
    assert s.count(old) == 1, (path, old, s.count(old))
    open(p, "w").write(s.replace(old, new))

J = "aurora_contracts/job.py"
sub(J, '    _warned: bool = False\n', '    paid: list = field(default_factory=list)\n    warn_at: float = 0.8\n')
a = open(os.path.join(root, J)).read()
start, end = a.index('    def spend(self'), a.index('def next_trust')
sub(J, a[start:end], '''    def afford(self, cost, desktop=None, requests=1):
        """Ask before the first effect. desktop is (spent by its other jobs, its budget), or None."""
        if not cost >= 0:
            raise BadMove("budget: a cost is zero or more")
        if not self.spent_money + cost <= self.budget_money + 1e-9:
            raise BadMove("job budget: cost %g, left %g" % (cost, self.budget_money - self.spent_money))
        if desktop and not desktop[0] + self.spent_money + cost <= desktop[1] + 1e-9:
            raise BadMove("desktop budget: cost %g, left %g"
                          % (cost, max(desktop[1] - desktop[0] - self.spent_money, 0)))
        if self.spent_requests + requests > self.budget_requests:
            raise BadMove("budget limit reached: requests")

    def spend(self, money=0.0, requests=1, desktop=None, ref=None):
        """Refuse past the job's or the desktop's limit, and warn once at warn_at of either.
        The same ref is paid once, so it is safe to call again after a kill."""
        if ref is None or ref not in self.paid:
            self.afford(money, desktop, requests)
            self.spent_money += money
            self.spent_requests += requests
            if ref is not None:
                self.paid.append(ref)
        used = max(self.spent_money / self.budget_money if self.budget_money else 0,
                   self.spent_requests / self.budget_requests if self.budget_requests else 0,
                   (desktop[0] + self.spent_money) / desktop[1] if desktop and desktop[1] else 0)
        warned = any(e["type"] == "budget.warn" and e["job"] == self.id for e in self.ledger.events)
        if used >= self.warn_at - 1e-9 and not warned:
            self._emit("budget.warn", "aurora", {"id": self.id, "used": used, "cap": 1.0})

''')

B = "breaks.py"
sub(B, "'if m > self.budget_money or r > self.budget_requests:'", "'if not self.spent_money + cost <= self.budget_money + 1e-9:'")
sub(B, "'used > 0.8', 'used > 0.95'", "'used >= self.warn_at - 1e-9', 'used > 0.95'")

C = "aurora_slice/core.py"
sub(C, 'from aurora_contracts.job import Job\n', 'from aurora_contracts.job import BadMove, Job\n')
sub(C, '''        job = Job(jid, plan["asker"]["id"], plan["desktop"], "line", ("yield-analyst",), ("mock",), 1.0, 10,
                  ledger=Silent() if quiet else self.ledger)
''', '''        warn = self.settings.get("aur.warn", restore.who(plan["asker"])) / 100
        job = Job(jid, plan["asker"]["id"], plan["desktop"], "line", ("yield-analyst",), ("mock",),
                  float(self.story.get("job_budget", 120)), 10, ledger=Silent() if quiet else self.ledger,
                  warn_at=warn)
''')
sub(C, '''        if d["kind"] == "worker":
            self.bridges[job.id].decide(item_id, approver, decision="approve")
''', '''        if d["kind"] == "start" and perm.may_approve(approver, d["owner"], d["effect"], d["desktop"]):
            self._must_afford(job)          # the start is the first effect; the item stays open
        if d["kind"] == "worker":
            self.bridges[job.id].decide(item_id, approver, decision="approve")
''')
sub(C, '''    def _regrant(self, x):''', '''    def _money(self, job):
        """This run's cost, and (spent by the desktop's other jobs, its budget) if it has a budget."""
        limit = self.story.get("desktop_budget")
        spent = sum(j.spent_money for j in self.jobs.values() if j is not job and j.desktop == job.desktop)
        return float(self.story.get("cost", 1)), None if limit is None else (spent, float(limit))

    def _must_afford(self, job):
        try:
            job.afford(*self._money(job))
        except BadMove as why:
            self.ledger.emit("policy.block", "aurora", job.desktop, job=job.id,
                             data={"id": job.id, "rule": str(why)})
            raise perm.Refused("%s; nothing was run" % why)

    def _regrant(self, x):''')
sub(C, '            self._run_start(job, x)\n', '            self._run_start(job, x, key)\n')
sub(C, '    def _run_start(self, job, x):\n', '    def _run_start(self, job, x, key):\n')
sub(C, '''        self._release(job, x)
        p = restore.who(self.plan[job.id]["asker"])
''', '''        self._release(job, x)
        cost, desktop = self._money(job)      # paid once for each yes, and before the worker can act
        job.spend(cost, desktop=desktop, ref=key)
        p = restore.who(self.plan[job.id]["asker"])
''')
sub(C, '''        if not job.spent_requests:
            job.spend()
''', '')

sub("tests/test_job.py", '''    for _ in range(8):
        j.spend()
    assert "budget.warn" not in types(ledger)
    j.spend()                             # 9 of 10: above 80 percent''', '''    for _ in range(7):
        j.spend()
    assert "budget.warn" not in types(ledger)
    j.spend()                             # 8 of 10: at 80 percent
    assert types(ledger).count("budget.warn") == 1
    j.spend()''')
