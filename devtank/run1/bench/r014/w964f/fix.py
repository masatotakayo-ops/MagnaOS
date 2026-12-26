p="edit.py"; s=open(p).read()
def sub(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
sub(r"""sub(J, '    _warned: bool = False\n', '    _warned: bool = False\n    warn_at: float = 0.8\n')""",
    r"""sub(J, '    _warned: bool = False\n', '    paid: list = field(default_factory=list)\n    warn_at: float = 0.8\n')""")
a=s.index('sub(J, a[start:end]'); b=s.index('C = "aurora_slice/core.py"')
s=s[:a]+"""sub(J, a[start:end], '''    def afford(self, cost, desktop=None, requests=1):
        \"\"\"Ask before the first effect. desktop is (spent by its other jobs, its budget), or None.\"\"\"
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
        \"\"\"Refuse past the job's or the desktop's limit, and warn once at warn_at of either.
        The same ref is paid once, so it is safe to call again after a kill.\"\"\"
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
sub(J, '    _warned: bool = False\\n', '')

B = "breaks.py"
sub(B, "'if m > self.budget_money or r > self.budget_requests:'", "'if not self.spent_money + cost <= self.budget_money + 1e-9:'")
sub(B, "'used > 0.8', 'used > 0.95'", "'used >= self.warn_at - 1e-9', 'used > 0.95'")

"""+s[b:]
sub('"""This run\'s cost, and (spent on the desktop, its budget) if the desktop has a budget."""',
    '"""This run\'s cost, and (spent by the desktop\'s other jobs, its budget) if it has a budget."""')
sub("self.jobs.values() if j.desktop == job.desktop)", "self.jobs.values() if j is not job and j.desktop == job.desktop)")
sub('''        if not x.get("spent"):      # paid once for each yes, and before the worker can act
            x["spent"] = True
            cost, desktop = self._money(job)
            job.spend(cost, desktop=desktop)
''', '''        cost, desktop = self._money(job)      # paid once for each yes, and before the worker can act
        job.spend(cost, desktop=desktop, ref=key)
''')
MARK = "sub(C, '''        self._release(job, x)\n"
sub(MARK, """sub(C, '            self._run_start(job, x)\\n', '            self._run_start(job, x, key)\\n')
sub(C, '    def _run_start(self, job, x):\\n', '    def _run_start(self, job, x, key):\\n')
""" + MARK)
open(p,"w").write(s)

t=open("test_budget.py").read()
t=t.replace('def test_the_job_budget_and_the_warn_setting():','''def test_an_affordable_second_run_is_paid_and_warns_once():
    s, me = start(cost=40, desktop_budget=90)
    s.say(s.story["request"], me)
    s.say("approve the start", me)
    good, s.story["facts"] = s.story["facts"], ["nope"]
    s.say("approve the send", me)
    s.story["facts"] = good
    s.say("run it again", me)
    s.say("approve the start", me)
    assert s.jobs["J1"].spent_money == 80 and feed(s).count("budget.warn") == 1
    s.say("approve the send", me)
    assert s.jobs["J1"].state == "done"
    whole(s)

def test_contract_pays_one_ref_once():
    ledger = Ledger(lambda a, b: "s", lambda a, b, sig: True)
    j = Job("J1", "mo", "plant", "p", ("a",), ("e",), 10.0, 10, ledger=ledger)
    for _ in range(3):
        j.spend(8, desktop=(0, 8), ref="D1")
    assert (j.spent_money, j.spent_requests) == (8, 1)
    assert [e["type"] for e in ledger.events].count("budget.warn") == 1

def test_the_job_budget_and_the_warn_setting():''')
open("test_budget.py","w").write(t)

p=open("plants.py").read()
a=p.index("P = ["); b=p.index("src, caught")
p=p[:a]+r'''D = "if desktop and not desktop[0] + self.spent_money + cost <= desktop[1] + 1e-9:"
P = [(J, "if not cost >= 0:", "if False:"),
     (J, "if not self.spent_money + cost <= self.budget_money + 1e-9:", "if False:"),
     (J, D, "if desktop and desktop[0] + self.spent_money + cost > desktop[1] + 1e-9:"),
     (J, D, "if False:"),
     (J, "cost <= desktop[1] + 1e-9:", "cost <= desktop[1]:"),
     (J, "used >= self.warn_at - 1e-9", "used > self.warn_at"),
     (J, "(desktop[0] + self.spent_money) / desktop[1] if desktop and desktop[1] else 0", "0"),
     (J, "used >= self.warn_at - 1e-9 and not warned", "used >= self.warn_at - 1e-9"),
     (J, "if ref is None or ref not in self.paid:", "if True:"),
     (J, "                self.paid.append(ref)", "                pass"),
     (C, "            self._must_afford(job)          #", "            pass          #"),
     (C, ' and perm.may_approve(approver, d["owner"], d["effect"], d["desktop"]):\n            self._must', ':\n            self._must'),
     (C, "job.spend(cost, desktop=desktop, ref=key)", "job.spend(ref=key)"),
     (C, "job.spend(cost, desktop=desktop, ref=key)", "job.spend(cost, ref=key)"),
     (C, "job.spend(cost, desktop=desktop, ref=key)", "job.spend(cost, desktop=desktop, ref=job.id)"),
     (C, "if j is not job and j.desktop == job.desktop)", "if False)"),
     (C, "warn_at=warn)", "warn_at=0.8)"),
     (C, 'float(self.story.get("job_budget", 120))', "120.0"),
     (C, '            self.ledger.emit("policy.block", "aurora", job.desktop, job=job.id,\n                             data={"id": job.id, "rule": str(why)})\n', "")]
'''+p[b:]
open("plants.py","w").write(p)
