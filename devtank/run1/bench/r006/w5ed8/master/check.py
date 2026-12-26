#!/usr/bin/env python3
"""The one command: python3 check.py
Runs every test, then breaks each contract on a temporary copy and requires its test to fail.
Fails on: a contract without a test or a planted break, a skipped test, or a test that imports
the package from outside this folder. Needs Python 3.11 or later and pytest."""
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Contracts the gate asks for. Removing one together with its test still fails.
REQUIRED = ["jobs", "events", "settings", "permissions"] + ["adapters/" + n for n in (
    "agentverse", "noca", "openshell", "freefall", "skyfall", "hover", "nemo", "buzz",
    "livekit", "livekit_agents", "keycloak", "tauri")]
ENV = {k: v for k, v in os.environ.items() if not k.startswith(("PYTEST", "PYTHON"))}
ENV["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"


def pytest(root, *tests):
    """Run pytest on root. Returns (exit code, [(test file stem, outcome)], output)."""
    with tempfile.TemporaryDirectory() as tmp:
        xml = Path(tmp, "r.xml")
        run = subprocess.run(
            [sys.executable, "-P", "-B", "-m", "pytest", "-q", "-c", "pytest.ini", "--rootdir=.",
             "--confcutdir=.", "-p", "no:cacheprovider", "-o", "junit_family=xunit1",
             f"--junitxml={xml}", *tests], cwd=root, env=ENV, capture_output=True, text=True)
        rows = []
        if xml.exists():
            for case in ET.parse(xml).iter("testcase"):
                bad = [c.tag for c in case if c.tag in ("failure", "error", "skipped")]
                rows.append((Path(case.get("file", "?")).stem, bad[0] if bad else "passed"))
    return run.returncode, rows, run.stdout + run.stderr


def main():
    if sys.version_info < (3, 11):
        print("FAIL: Python 3.11 or later is needed")
        return 2
    try:
        import pytest as _  # noqa: F401
    except ImportError:
        print("FAIL: pytest is not installed (python3 -m pip install pytest)")
        return 2
    contracts = sorted(
        p.relative_to(HERE / "aurora_contracts").with_suffix("").as_posix()
        for p in (HERE / "aurora_contracts").rglob("*.py") if p.name != "__init__.py")
    breaks = runpy.run_path(str(HERE / "breaks.py"))["BREAKS"]
    code, rows, out = pytest(HERE)
    problems = [] if code == 0 else [f"pytest exit {code}", out[-2000:]]
    print(f"{'contract':28} {'passed':>6} {'other':>6} {'breaks caught':>14}")
    caught_all = 0
    problems += [f"{n}: required contract is missing" for n in REQUIRED if n not in contracts]
    for name in contracts:
        stem = "test_" + name.split("/")[-1]
        mine = [o for f, o in rows if f == stem]
        passed = mine.count("passed")
        planted = [b for b in breaks if b[0] == name]
        caught = 0
        for _, old, new in planted:
            with tempfile.TemporaryDirectory() as tmp:
                copy = Path(tmp, "c")
                shutil.copytree(HERE, copy, ignore=shutil.ignore_patterns("__pycache__", ".git"))
                target = copy / "aurora_contracts" / f"{name}.py"
                text = target.read_text()
                if text.count(old) != 1:
                    problems.append(f"{name}: break text found {text.count(old)} times: {old!r}")
                    continue
                target.write_text(text.replace(old, new))
                rc, got, _out = pytest(copy, f"tests/{stem}.py")
                if rc == 1 and any(o == "failure" for _f, o in got):
                    caught += 1
                else:
                    problems.append(f"{name}: tests did not fail on break {old!r} (exit {rc})")
        caught_all += caught
        print(f"{name:28} {passed:6} {len(mine) - passed:6} {caught:7} of {len(planted)}")
        if not passed:
            problems.append(f"{name}: no passing test in tests/{stem}.py")
        if not planted:
            problems.append(f"{name}: no planted break in breaks.py")
        if len(mine) != passed:
            problems.append(f"{name}: {len(mine) - passed} tests not passed (skips count)")
    total = sum(o == "passed" for _, o in rows)
    print(f"tests passed: {total} of {len(rows)}; contracts: {len(contracts)}; "
          f"breaks caught: {caught_all} of {len(breaks)}")
    for p in problems:
        print("FAIL:", p)
    print("RESULT:", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
