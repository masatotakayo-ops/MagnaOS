"""Open slots 2 and 3: delete the stand-in worker from a copy of master, plug the ticket-queue worker in,
and run the story, the poisoned email, the kill sweeps and the double kill. core.py is hashed in both runs.
    python3 tools/no_standin.py [double]      (double also runs the two-kill sweep, about 4 minutes)"""
import hashlib, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.dirname(HERE)
TICKET = "aurora_slice.ticket_worker:make"

def sh(root, *args, worker=None, timeout=280):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", **({"AURORA_WORKER_FACTORY": worker} if worker else {}))
    p = subprocess.run([sys.executable, "-B", *args], cwd=root, env=env, capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout + p.stderr).strip().splitlines()

def sha(root):
    with open(os.path.join(root, "aurora_slice", "core.py"), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]

SAY = r'''
from aurora_slice import core
from aurora_slice.__main__ import person
import os
for name in ("story.json", "injection.json"):
    s = core.Slice(core.load_story(os.path.join(core.CONFIG, name))); me = person(s.story)
    s.say(s.story["request"], me); s.say("approve the start", me)
    for i in [i for i, d in s.board.decide.items() if d["kind"] == "worker"]:
        s.say("reject " + i, me)
    for i in [i for i, d in s.board.decide.items() if d["kind"] == "effect"]:
        s.say("reject " + i, me)
    s.say("approve the send", me)
    print(name, type(s.noca_mock).__name__, s.jobs["J1"].state, "group", len(s.buzz_mock.log), "outside",
          len(s.mail_out) + s.worker.sent())
'''
d = os.path.join(tempfile.mkdtemp(), "c")
shutil.copytree(M, d, ignore=shutil.ignore_patterns("__pycache__"))
p = os.path.join(d, "aurora_slice", "mocks.py")
s = open(p).read()
a, b = s.index("class MockNoca:"), s.index("class MockBuzz:")
open(p, "w").write(s[:a] + s[b:])
bad = 0
print("stand-in present: core.py", sha(M), " stand-in deleted: core.py", sha(d))
for root, worker, label in ((M, None, "stand-in"), (d, TICKET, "ticket worker, stand-in deleted")):
    print("==", label)
    code, out = sh(root, "-c", SAY, worker=worker); bad += code; print("\n".join(out[-4:]))
    for story in ("clean", "reject", "approve"):
        code, out = sh(root, "crash.py", "--story", story, "--single", "--stand-in-signature", worker=worker)
        bad += code; print(story, "|", " | ".join(out[:8]))
code, out = sh(d, "-c", "from aurora_slice import mocks; print(hasattr(mocks, 'MockNoca'))", worker=TICKET)
print("MockNoca still defined in the deleted copy:", out[-1])
if "double" in sys.argv:
    for story in ("clean", "reject"):
        code, out = sh(d, "crash.py", "--story", story, "--step", "3", "--stand-in-signature", worker=TICKET, timeout=900)
        bad += code; print("double,", story, "|", " | ".join(out[:10]))
sys.exit(1 if bad else 0)
