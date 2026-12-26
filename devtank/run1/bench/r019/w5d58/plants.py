"""Break each new layer in a copy of master/: each break must fail a test (run build.sh first)."""
import os, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__))
def run(name, path, a, b, tests):
    d = os.path.join(tempfile.mkdtemp(), "m")
    shutil.copytree(os.path.join(here, "master"), d, ignore=shutil.ignore_patterns("__pycache__"))
    s = open(os.path.join(d, path)).read()
    assert s.count(a) >= 1, (name, a)
    open(os.path.join(d, path), "w").write(s.replace(a, b, 1))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", *tests], cwd=d, capture_output=True, text=True)
    print("%-8s %s: %s" % ("CAUGHT" if r.returncode else "MISSED", name, r.stdout.strip().splitlines()[-1]))
    shutil.rmtree(os.path.dirname(d))
    return r.returncode != 0
T, C = ["tests/test_refusals.py"], "aurora_slice/core.py"
res = [
 run("approve not recorded", C, '    @records_refusal("approve")\n', "", T),
 run("deny not recorded", C, '    @records_refusal("deny")\n', "", T),
 run("sentence naming no item not recorded", C, "if asked and not self._answered(start):", "if False:", T),
 run("recorded twice", C, "if asked and not self._answered(start):", "if asked:", T),
 run("caller text copied into the Ledger", C, 'else "unnamed"', "else str(item_id)", T),
 run("door refusal dropped", C, 'if verb not in ("approve", "deny"):', "if True:", T),
 run("blank detection cell", "specs/decide/design.md", "now: event `admin.action` in `aurora_slice/core.py:Slice.refused_attempt`; seen by: admin", "", ["tests/test_designs.py"]),
 run("detection names code that does not emit it", "specs/decide/design.md", "core.py:Slice.refused_attempt`; seen", "core.py:Slice.status`; seen", ["tests/test_designs.py"]),
]
print("%d of %d breaks caught" % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
