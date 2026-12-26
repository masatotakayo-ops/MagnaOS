"""Plants one defect at a time into repaired/ and records whether l1probe turns a PASS into a GAP."""
import os, re, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__))
def passes(d):
    out = subprocess.run([sys.executable, os.path.join(here, "l1probe.py"), d], capture_output=True, text=True, timeout=60).stdout
    return {l.split()[1] for l in out.splitlines() if l.startswith("PASS")}
src = open(os.path.join(here, "repaired/aurora_contracts/job.py")).read()
base = passes(os.path.join(here, "repaired"))
plants = [("drop event " + e, '"%s"),' % e, 'None),') for e in ("worker.started", "worker.held", "worker.released", "worker.done", "verify.pass", "verify.fail")]
plants += [("reverse event " + a, '("done", "verify.pass")', '("done", "verify.fail")') for a in ("verify.pass",)]
plants += [("drop event job.cancelled", '("cancelled", "job.cancelled")', '("cancelled", None)'),
           ("drop event job.failed", '("failed", "job.failed")', '("failed", None)'),
           ("drop blank-checker", "not str(checker).strip() or ", ""),
           ("drop engine-checker", " or checker in self.engines", ""),
           ("drop blank-evidence", "not any(str(x).strip() for x in evidence)", "not evidence"),
           ("drop agent-checker", "if checker in self.agents:", "if False:")]
caught = 0
for name, a, b in plants:
    assert src.count(a) == 1, name
    with tempfile.TemporaryDirectory(dir=here) as t:
        shutil.copytree(os.path.join(here, "repaired"), t, dirs_exist_ok=True)
        open(os.path.join(t, "aurora_contracts/job.py"), "w").write(src.replace(a, b))
        lost = sorted(base - passes(t))
    caught += bool(lost)
    print("%-28s %s" % (name, "CAUGHT " + " ".join(lost) if lost else "MISSED"))
print("%d of %d plants caught" % (caught, len(plants)))
