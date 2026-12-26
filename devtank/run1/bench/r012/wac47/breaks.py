"""Plant one break at a time in a copy of aurora_slice; the tests must fail for each."""
import pathlib, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent
B = [("if job.state != d[\"state\"]:\n            self._drop(item_id)\n            raise perm.Refused(\"that job is %s now\" % job.state)\n        if d", "if d"),
     ("if job.state != d[\"state\"]:\n            self._drop(item_id)\n            raise perm.Refused(\"that job is %s now\" % job.state)\n        item", "item"),
     ("job.cancel(p.id)\n        for i in [i for i, d in self.decide.items() if d[\"job\"] == job_id]:\n            self._drop(i)", "job.cancel(p.id)"),
     ("ok = len(new) == 1 and len(same) == 1 and said", "ok = True"),
     ("ok = len(new) == 1 and len(same) == 1 and said", "ok = len(same) >= 1 and said"),
     ("ok = len(new) == 1 and len(same) == 1 and said", "ok = len(new) == 1 and said"),
     ("ok = len(new) == 1 and len(same) == 1 and said", "ok = len(new) == 1 and len(same) == 1"),
     ("(?!\\w|\\.\\d)", ""),
     ("(?<![\\w.])", ""),
     ("self._propose(job_id, text)      # hold", "pass      # hold"),
     ("if p.kind != \"person\" or not m:", "if not m:"),
     ("if line != self.facts[\"line\"]:", "if False:"),
     ("perm.enter(p, desktop, self.places.get(channel))\n        perm.check(p, \"send\", desktop, data_class=\"internal\", target_class=self.places[channel].label)", "pass"),
     ("if job.state == \"held\":\n            job.release(approver)", "pass"),
     ("if not perm.may_approve(p, job.asked_by", "if False and perm.may_approve(p, job.asked_by"),
     # worker requests are refuse-only
     ("self._refuse_only(item, job)", "pass"),
     ("self.gate.pending.pop(item[\"id\"], None)\n        self.decide", "self.decide"),
     ("if d[\"then\"] is None:\n            perm.signed_in", "if False:\n            perm.signed_in"),
     ("data={\"cat\": \"noca\", \"act\": \"approve.refused\", \"obj\": item_id})", "data={\"cat\": \"noca\", \"act\": \"x\", \"obj\": item_id})"),
     ("if not (perm.may_approve(approver,", "if False and not (perm.may_approve(approver,"),
     ("self._stop_worker(job)               # first", "pass               # first"),
     ("if self.noca.call(p, \"stop\", job.desktop, {\"task_id\": job.id}).get(\"ok\") is not True:", "self.noca.call(p, \"stop\", job.desktop, {\"task_id\": job.id})\n        if False:"),
     ("self._emit(\"decision.done\", approver.id, job, {\"id\": i, \"outcome\": \"denied\"", "(\"decision.done\", approver.id, job, {\"id\": i, \"outcome\": \"denied\""),
     ("job.give_up(approver.id)", "pass"),
     ("            self._stop_worker(job)\n        job.cancel", "            pass\n        job.cancel")]
caught = 0
for i, (a, b) in enumerate(B):
    with tempfile.TemporaryDirectory() as d:
        for n in ("aurora_slice", "aurora_contracts", "tests"):
            shutil.copytree(HERE / n, pathlib.Path(d) / n)
        f = pathlib.Path(d) / "aurora_slice/core.py"
        s = f.read_text()
        assert s.count(a) == 1, ("anchor", a)
        f.write_text(s.replace(a, b))
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests"], cwd=d, capture_output=True)
        caught += r.returncode != 0
        if r.returncode == 0:
            print("SURVIVED", i, a[:60])
print("caught %d of %d" % (caught, len(B)))
