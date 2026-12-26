"""python3 -I plants.py <patched root>: remove one Replan rule at a time; tests/test_replan.py must fail."""
import os, shutil, subprocess, sys, tempfile
ROOT = sys.argv[1]
C, J, B = "aurora_slice/core.py", "aurora_contracts/job.py", "aurora_slice/bridge.js"
P = [
 ("fail goes back to running", J, '("replan", "verify.fail")', '("running", "verify.fail")'),
 ("no replan offer", C, '            self._replan(job_id, "unknown"', '            (job_id, "unknown"'),
 ("unreadable group raises", C, "            seen = None\n", "            raise\n"),
 ("unreadable source raises", C, "            wanted = []\n", "            raise\n"),
 ("no facts passes", C, "bool(new and wanted) and all(wanted) and", "bool(new) and"),
 ("failed rerun loses the offer", C, "                    self._replan(job_id, sent)        # offer it again; the job is still in replan\n", ""),
 ("rerun never leaves replan", C, '                job.start("yield-analyst")\n', ""),
 ("rerun without a person", C, '            self._show(h.item, job, "Replan,', '            again(self.gate.approve(h.item["id"], p))\n            return\n            self._show(h.item, job, "Replan,'),
 ("card not painted replan", B, "  if(e.type==='verify.fail') paint('replan');", ""),
 ("no replan column", B, " TCOLS.splice(TCOLS.length-1,0,['replan','Replan']);", ""),
]
caught = 0
for name, path, old, new in P:
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(ROOT, d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        text = open(os.path.join(d, path)).read()
        assert text.count(old) == 1, (name, text.count(old))
        open(os.path.join(d, path), "w").write(text.replace(old, new))
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests/test_replan.py"],
                           cwd=d, capture_output=True, text=True, timeout=250)
    caught += r.returncode == 1
    print("%-8s %s" % ("caught" if r.returncode == 1 else "MISSED", name), flush=True)
print("%d of %d planted breaks caught" % (caught, len(P)))
