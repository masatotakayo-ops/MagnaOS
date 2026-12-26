"""Remove one budget rule at a time from a copy of master; test_budget.py or test_job.py must fail.
python3 plants.py <master dir>"""
import os, shutil, subprocess, sys, tempfile
J, C = "aurora_contracts/job.py", "aurora_slice/core.py"
D = "if desktop and not desktop[0] + self.spent_money + cost <= desktop[1] + 1e-9:"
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
src, caught = sys.argv[1], 0
for i, (path, old, new) in enumerate(P, 1):
    d = os.path.join(tempfile.mkdtemp(), "c")
    shutil.copytree(src, d, ignore=shutil.ignore_patterns("__pycache__"))
    s = open(os.path.join(d, path)).read()
    assert s.count(old) == 1, (i, old, s.count(old))
    open(os.path.join(d, path), "w").write(s.replace(old, new))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests/test_budget.py",
                        "tests/test_job.py"], cwd=d, capture_output=True, timeout=120)
    caught += r.returncode != 0
    if r.returncode == 0:
        print("SURVIVED", i, old, "->", new)
print("plants caught %d of %d" % (caught, len(P)))
