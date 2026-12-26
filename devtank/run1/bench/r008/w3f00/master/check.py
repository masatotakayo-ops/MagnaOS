#!/usr/bin/env python3
"""The one command: python3 check.py   [--only CONTRACT]
Runs every test, then breaks each contract on a temporary copy and requires its test to fail.
Fails on: a contract with no test file or no planted break, a required contract that is gone, a
skipped test (except the drift checks, which need the pinned clones), or a test that passes a break.
Needs Python 3.11 or later and pytest. (Guard from E0034, contracts from E0033.)"""
import concurrent.futures as cf, os, runpy, shutil, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ADAPTERS = "base agentverse noca openshell freefall skyfall hover buzz livekit keycloak tauri nemo livekit_agents".split()
# contract -> the test file that must fail when it breaks. A module not listed here fails the run.
TESTS = dict({"job": "job", "events": "events", "settings": "settings", "permissions": "permissions", "gate": "permissions",
              "front": "front_http", "constitution": "constitution", "specs": "specs"},
             **{"adapters/" + n: "adapters" for n in ADAPTERS})
ALSO = {"adapters/agentverse": ("front_http",)}     # a second test file that may catch a break
ENV = {k: v for k, v in os.environ.items() if not k.startswith(("PYTEST", "PYTHON", "AURORA_"))}
ENV["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
ENV["PYTHONDONTWRITEBYTECODE"] = "1"

def pytest(root, *tests):
    """(exit code, [(test file stem, outcome)], output)"""
    with tempfile.TemporaryDirectory() as tmp:
        xml = Path(tmp, "r.xml")
        run = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-c", os.devnull, "--rootdir=.", "--confcutdir=.",
                              "-p", "no:cacheprovider", "-o", "junit_family=xunit1", "--junitxml=%s" % xml,
                              *(tests or ["tests"])], cwd=root, env=ENV, capture_output=True, text=True)
        rows = []
        if xml.exists():
            for case in ET.parse(xml).iter("testcase"):
                bad = [c.tag for c in case if c.tag in ("failure", "error", "skipped")]
                stem = (case.get("file") or case.get("classname", "?").replace(".", "/")).split("/")[-1]
                rows.append((stem.removesuffix(".py"), bad[0] if bad else "passed"))
    return run.returncode, rows, run.stdout + run.stderr

def plant(brk):
    name, rel, old, new = brk
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp, "c")
        shutil.copytree(HERE, copy, ignore=shutil.ignore_patterns("__pycache__", ".git"))
        target = copy / rel
        text = target.read_text() if target.is_file() else ""
        if old not in text:
            return name, "break text not found: %r" % old
        target.write_text(text.replace(old, new, 1))
        test = "tests/test_%s.py" % TESTS.get(name, "none")
        rc, got, _ = pytest(copy, test, *("tests/test_%s.py" % x for x in ALSO.get(name, ())))
        ok = rc == 1 and any(o == "failure" for _f, o in got)
        return name, None if ok else "tests did not fail on break %r (exit %s)" % (old, rc)

def main(argv):
    if sys.version_info < (3, 11):
        print("FAIL: Python 3.11 or later is needed"); return 2
    only = argv[1] if argv[:1] == ["--only"] else None
    pkg = HERE / "aurora_contracts"
    found = sorted(p.relative_to(pkg).with_suffix("").as_posix() for p in pkg.rglob("*.py") if p.name != "__init__.py")
    breaks = runpy.run_path(str(HERE / "breaks.py"))["BREAKS"]
    code, rows, out = pytest(HERE)
    problems = [] if code == 0 else ["pytest exit %s\n%s" % (code, out[-1500:])]
    problems += ["%s: contract is not mapped to a test" % n for n in found if n not in TESTS]
    problems += ["%s: required contract is missing" % n for n in TESTS
                 if n not in ("constitution", "specs") and n not in found]
    skipped = [f for f, o in rows if o == "skipped" and f != "test_drift"]
    if skipped:
        problems.append("skipped tests count as failures: %s" % sorted(set(skipped)))
    chosen = [b for b in breaks if only in (None, b[0])]
    with cf.ThreadPoolExecutor(max_workers=int(os.environ.get("CHECK_JOBS", "2"))) as ex:
        results = list(ex.map(plant, chosen))
    print("%-26s %-16s %6s %14s" % ("contract", "test file", "passed", "breaks caught"))
    for name in sorted(TESTS):
        stem = "test_" + TESTS[name]
        passed = sum(f == stem and o == "passed" for f, o in rows)
        mine = [p for n, p in results if n == name]
        print("%-26s %-16s %6d %7d of %d" % (name, stem, passed, mine.count(None), len(mine)))
        if not passed:
            problems.append("%s: no passing test in tests/%s.py" % (name, stem))
        if not any(b[0] == name for b in breaks):
            problems.append("%s: no planted break in breaks.py" % name)
    problems += ["%s: %s" % (n, p) for n, p in results if p]
    total = sum(o == "passed" for _, o in rows)
    print("tests passed: %d of %d; contracts: %d; breaks caught: %d of %d" %
          (total, len(rows), len(found), sum(p is None for _, p in results), len(results)))
    for p in problems:
        print("FAIL:", p)
    print("RESULT:", "FAIL" if problems else "PASS")
    return 1 if problems else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
