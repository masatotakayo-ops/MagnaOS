"""One break per guard on a throwaway copy; tests/test_ask_answer.py must go red each time, then stay green."""
import os, shutil, subprocess, sys, tempfile
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "master")
A, C = "aurora_slice/answer.py", "aurora_slice/core.py"
PLANTS = [
 ("command word reaches the model", A, "(?:approve|deny|", "(?:deny|"),
 ("answered without the done report", A, ' and reply.get("done") is True', ""),
 ("lock held over the model call", A, "    reply, error = None, None\n    try:", "    reply, error = None, None\n    lock.acquire()\n    try:"),
 ("restart sends it to the worker", C, 'if self.plan[jid].get("kind") == "answer":\n                if', 'if False:\n                if'),
 ("no budget check", A, "        app._must_afford(job)\n", ""),
 ("a viewer makes a job", A, 'perm.check(p, "write"', 'perm.check(p, "read"'),
 ("answer job blocks the story", C, ' and self.plan[i].get("kind") != "answer"', ""),
 ("cancelled job keeps the answer", A, '    if job.state != "running":', '    if False:'),
]
bad = 0
for name, path, old, new in PLANTS + [("no break", None, None, None)]:
    d = tempfile.mkdtemp(); t = os.path.join(d, "m")
    shutil.copytree(M, t, ignore=shutil.ignore_patterns("__pycache__"))
    if path:
        s = open(os.path.join(t, path)).read()
        assert s.count(old) == 1, (name, s.count(old))
        open(os.path.join(t, path), "w").write(s.replace(old, new))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_ask_answer.py"],
                       cwd=t, capture_output=True, text=True, timeout=200)
    good = (r.returncode != 0) if path else r.returncode == 0
    bad += not good
    print("%s  %s: %s" % ("PASS" if good else "FAIL", name, r.stdout.strip().splitlines()[-1]), flush=True)
    shutil.rmtree(d)
print("plants: %d wrong of %d" % (bad, len(PLANTS) + 1))
sys.exit(1 if bad else 0)
