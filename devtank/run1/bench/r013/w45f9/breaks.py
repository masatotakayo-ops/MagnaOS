"""Planted breaks: each removes one guard from a copy; tests/test_hands.py must fail."""
import os, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__))
P = [("network namespace", '"unshare", "--net",', '"unshare",'),
     ("read-only mounts", 'mount -o remount,bind,ro "$m"', 'true "$m"'),
     ("read-only mounts and their check", 'mount -o remount,bind,ro "$m"', 'true "$m"', 's[m]!="ro"', '0'),
     ("drop to nobody", "--reuid=65534 --regid=65534 --clear-groups --inh-caps=-all --bounding-set=-all", ""),
     ("prefix path check", "os.path.commonpath([full, project]) != project", "not full.startswith(project)"),
     ("links not resolved", "full = os.path.realpath(full)\n", "full = os.path.normpath(full)\n"),
     ("worker names the effect", 'if op == "write_outside":', 'if False:'),
     ("no re-check after approval", 'raise perm.Refused("the path changed since it was judged")', 'pass'),
     ("cancel ignored", '                    if job.state in ("cancelled", "failed"):\n                        raise perm.Refused("that job is over")\n', ''),
     ("retry makes a second item", "if self.held.get(key) in s.board.decide:", "if False:"),
     ("no ready check", "if not ready:", "if child.returncode == 97:"),
     ("no request cap", "if len(replies) == 50:", "if False:"),
     ("refusals not recorded", '"cat": "worker", "act": "refused"', '"cat": "worker", "act": "noted"'),
     ("air-gap stops the sandbox", "egress._here.refused = None ", "pass "),
    ]
c = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_hands.py"], cwd=H,
                   capture_output=True, text=True, timeout=90)
if c.returncode:
    sys.exit("control (no break) fails, so the plants prove nothing: " + c.stdout[-400:])
caught = 0
for name, *edits in P:
    d = tempfile.mkdtemp(); shutil.copytree(H, d + "/c", ignore=shutil.ignore_patterns("__pycache__"))
    f = d + "/c/aurora_slice/hands.py"; t = open(f).read()
    for a, b in zip(edits[::2], edits[1::2]):
        assert t.count(a) == 1, (name, a); t = t.replace(a, b)
    open(f, "w").write(t)
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests/test_hands.py"],
                       cwd=d + "/c", capture_output=True, text=True, timeout=90)
    caught += r.returncode != 0
    failed = [l.split("::")[1].split(" ")[0] for l in r.stdout.splitlines() if l.startswith("FAILED")]
    print("%-34s %s %s" % (name, "caught" if r.returncode else "SURVIVED", " ".join(failed)))
    shutil.rmtree(d)
print("%d of %d planted breaks caught" % (caught, len(P)))
sys.exit(caught != len(P))
