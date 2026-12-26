#!/usr/bin/env python3
"""The G2 master as one runnable model.   python3 model.py [--hazards] [--entries] [--before OLD_MASTER]
--entries re-measures what each entry merged in round 8 claims (E0037, E0040, E0041, E0042) on this
master; --before runs the same probes on another master (bench/r007/w3ebb/master is E0038).
Probes that need the pinned clones and rustc read AURORA_CLONES and say "skipped" without it.
It predicts: one command on an empty copy of master/ passes, with N of N planted breaks caught,
55 of 55 features specified, 19 contracts, and the gap counts of the matrix.
Valid only for the 55 features and matrix it was built from; any other input is refused.
Numbers are read from master/ files, never restated here, except the range guard and each merged
entry's own claim, which this script re-measures."""
import collections, hashlib, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

M = Path(__file__).resolve().parent / "master"
FEATURES_SHA = "8311ba0395f90db6acdbb8ded89926d469e5ae54ba295e305a26fb367f9b03b3"

def refuse(why):
    print("REFUSED (outside the valid range):", why); sys.exit(3)

def run(folder, *args):
    return subprocess.run([sys.executable, "-B", "check.py", *args], cwd=folder, capture_output=True, text=True)

def in_range():
    raw = (M / "spec/features.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != FEATURES_SHA:
        refuse("features.json is not the list this master was built from; rebuild matrix and specs")
    ids = [f["id"] for f in json.loads(raw)]
    rows = {}
    for line in (M / "spec/matrix.md").read_text().splitlines():
        c = [x.strip() for x in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if len(c) == 6 and c[0] in ids:
            rows[c[0]] = c[1]
    if set(rows) != set(ids):
        refuse("matrix rows do not match the features: %s" % sorted(set(ids) ^ set(rows)))
    return rows

def hazards():
    """E0034's claim: the one command fails when the suite is hollowed out."""
    def case(label, edit, only="job"):
        with tempfile.TemporaryDirectory() as tmp:
            c = Path(tmp, "c"); shutil.copytree(M, c, ignore=shutil.ignore_patterns("__pycache__"))
            edit(c)
            r = run(c, "--only", only)
            print("hazard %-38s check.py exit %d" % (label, r.returncode)); return r.returncode == 1
    def append(path, text):
        return lambda c: (c / path).write_text((c / path).read_text() + text)
    def gut(c):
        (c / "tests/test_job.py").write_text("def test_nothing():\n    pass\n")
    def drop_both(c):
        (c / "aurora_contracts/job.py").unlink(); (c / "tests/test_job.py").unlink()
    ok = [case("test file deleted", lambda c: (c / "tests/test_job.py").unlink()),
          case("new contract with no test", lambda c: (c / "aurora_contracts/extra.py").write_text("X = 1\n")),
          case("contract deleted with its test", drop_both),
          case("skipped test", append("tests/test_job.py", "\nimport pytest\ndef test_s():\n    pytest.skip('x')\n")),
          case("test file gutted", gut)]
    print("hazards caught: %d of %d" % (sum(ok), len(ok))); return all(ok)

def entries(master):
    """One probe per merged entry, run against `master` (this one, or an older one)."""
    def probe(label, script, *args):
        r = subprocess.run([sys.executable, "-B", str(M / "tools" / script), str(master), *args], capture_output=True, text=True)
        print(label + " " + (r.stdout.strip().replace("\n", "\n      ") if r.returncode == 0 else "FAILED " + r.stderr[-300:]))
        return r.returncode == 0
    ok = probe("E0037", "probe_reuse.py") & probe("E0040", "probe_payload.py")
    settings = json.loads((master / "aurora_contracts/data/settings.json").read_text())
    print("E0041 settings %d, with default and lock field %d, locked for a new company %d" % (
          len(settings), sum("default" in s and "lock" in s for s in settings), sum(bool(s.get("lock")) for s in settings)))
    clones = os.environ.get("AURORA_CLONES")
    if not (clones and shutil.which("rustc")):
        print("E0042 skipped: set AURORA_CLONES and have rustc"); return ok
    with tempfile.TemporaryDirectory() as tmp:
        src = subprocess.run([sys.executable, "-I", str(M / "tools/cut_agentd_resolve.py"), clones + "/AgentVerse-OS"],
                             capture_output=True, text=True, check=True).stdout
        Path(tmp, "r.rs").write_text(src)
        subprocess.run(["rustc", "--edition", "2021", "-o", tmp + "/r", tmp + "/r.rs"], check=True, capture_output=True)
        return probe("E0042", "probe_paths.py", tmp + "/r") and ok

def main():
    rows = in_range()
    n = collections.Counter(rows.values())
    print("E0030 matrix: %d covered, %d partial, %d missing of %d" % (n["covered"], n["partial"], n["missing"], len(rows)))
    r = run(M)
    print("E0033 and E0034 contracts and guard:", " ".join(x for x in r.stdout.splitlines() if x.startswith(("tests passed", "RESULT"))))
    l3 = subprocess.run([sys.executable, "-B", "tools/l3check.py", "specs", "--matrix", "spec/matrix.md", "--package", "."],
                        cwd=M, capture_output=True, text=True)
    print("E0032 specs:", l3.stdout.strip().splitlines()[-1])
    events = json.loads((M / "aurora_contracts/data/events.json").read_text())
    settings = json.loads((M / "aurora_contracts/data/settings.json").read_text())
    print("events typed: %d of %d have fields (the rest take none: %s)" % (sum(bool(e["fields"]) for e in events.values()),
          len(events), [k for k, e in events.items() if not e["fields"]]))
    print("settings with default and lock field: %d of %d" % (sum("default" in s and "lock" in s for s in settings), len(settings)))
    print("missing rows with a reuse-first candidate: %d of %d" % (len(json.loads((M / "spec/candidates.json").read_text())), n["missing"]))
    ok = r.returncode == 0 and l3.returncode == 0
    print("missing rows with unread permissive results: %d, unread results %d" % (
          sum(bool(c["unread"]) for c in json.loads((M / "spec/candidates.json").read_text()).values()),
          sum(len(c["unread"]) for c in json.loads((M / "spec/candidates.json").read_text()).values())))
    if "--before" in sys.argv:
        old = Path(sys.argv[sys.argv.index("--before") + 1]).resolve()
        print("--- the same probes on", old.parent.name); entries(old); print("--- this master")
    if "--entries" in sys.argv:
        ok = entries(M) and ok
    if "--hazards" in sys.argv:
        ok = hazards() and ok
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
