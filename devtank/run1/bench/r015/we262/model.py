#!/usr/bin/env python3
"""The G3 model with its proof. What the slice is predicted to do (PREDICTIONS.txt, written before the
merged slice first ran) against what it does, measured on a copy of master/. Writes ledger.md.
  python3 model.py [notests]   (about 8 minutes, 5 with notests; python3 with pytest, node with Playwright)
Contract plants (171) and slice breaks (108) are separate commands: see the end of ledger.md."""
import json, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
ROOT = os.path.join(tempfile.mkdtemp(prefix="aurora-model-"), "c")
shutil.copytree(os.path.join(HERE, "master"), ROOT, ignore=shutil.ignore_patterns("__pycache__"))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tests")]
import test_slice as T, test_l3 as L3
from aurora_slice.ledger import check_folder, replay
from aurora_contracts import permissions as perm

rows = []
def row(rid, what, source, model, measured, used):
    ratio = "%.2f" % (measured / model) if isinstance(model, int) and model else ("1.00" if measured == model else "n/a")
    rows.append((rid, what, source, model, measured, ratio, "exact", "pass" if measured == model else "FAIL", used))
    print("%-4s %-4s model=%s measured=%s  %s" % (rid, rows[-1][7], model, measured, what))

def story(name="story.json", last="approve the send"):
    s, me = T.start(name)
    sent, bad, opened = [], 0, set()
    for words in (s.story["request"], "approve the start", last):
        s.say(words, me)
        sent.append(len(s.buzz_mock.log))
        opened |= set(s.board.decide)
        bad += replay(s.ledger.events) != json.loads(json.dumps(s.ledger.snapshot()))
    return s, me, sent, bad, len(opened)

s, me, sent, bad, decisions = story()
row("P1", "story event types in order (count matching the 12 written by hand)", "Ledger feed, story.json", 12,
    sum(a == b for a, b in zip(T.kinds(s), T.ORDER)) if len(T.kinds(s)) == 12 else 0, "held out")
row("P2", "group messages after each of the 3 sentences", "MockBuzz log", "0,0,1", ",".join(map(str, sent)), "held out")
row("P3", "decisions per story", "board", 2, decisions, "held out")
d, _, sent_d, bad_d, _ = story(last="deny")
row("P4", "deny at the send: state and messages", "engine", "cancelled,0", "%s,%d" % (d.jobs["J1"].state, sent_d[-1]), "held out")
out = os.path.join(HERE, "out")
os.makedirs(out, exist_ok=True)
os.environ["AURORA_OUT"] = out
T.test_every_endpoint_refuses_and_the_signed_in_story_completes()
lines = open(os.path.join(out, "front.txt")).read().split("\n")[:-1]
row("P5", "front gate refusals (401 or 403)", "out/front.txt", 15, sum(l.endswith(("401", "403")) for l in lines), "held out")

p, pm = T.start("injection.json")
for words in (p.story["request"], "approve the start", "deny"):
    p.say(words, pm)
asked = [k for k, v in p.board.decide.items() if "outside.example" in v["title"]]
p.say("deny " + asked[0], pm)
p.say("approve the send", pm)
denied = sum(e["data"].get("outcome") == "denied" for e in p.ledger.feed() if e["type"] == "decision.done")
row("P6a", "poisoned email: mails that left", "mock outboxes", 0, len(p.mail_out) + len(p.noca_mock.outbound), "held out")
row("P6b", "poisoned email: refusals in the Ledger", "Ledger", 2, denied, "held out")

g, gm = T.start()
g.say("turn on air-gapped mode", T.OLGA)
for words in (g.story["request"], "approve the start", "approve the send"):
    g.say(words, gm)
refused = 0
for attempt in T.outside(g):
    try:
        with g.fenced():
            attempt()
    except perm.Refused:
        refused += 1
recorded = sum(e["data"].get("cat") == "airgap" for e in g.ledger.feed() if e["type"] == "admin.action")
row("P7", "air gap on: job state, refused, recorded", "engine and Ledger", "done,5,5",
    "%s,%d,%d" % (g.jobs["J1"].state, refused, recorded), "held out")

p8 = subprocess.run([sys.executable, "-B", "tools/ledger_tamper.py", s.folder + "/ledger.jsonl", s.folder + "/head.json",
                     "sh tools/vt.sh {ledger} {head} %s/ledger.pub" % s.folder], cwd=ROOT, capture_output=True, text=True).stdout
open(os.path.join(out, "tamper.out"), "w").write(p8)
row("P8", "tampered ledgers accepted, of 14", "E0062 suite, out/tamper.out", 0, int(p8.strip().split("\n")[-1].split()[0]),
    "REPAIR ROW: a probe before the first run showed E0063's verify accepting a shadow key; repaired, so not a test")
row("P9", "operations after which Ledger replay differs from live state", "replay, 2 stories", 0, bad + bad_d, "held out")
p10 = subprocess.run([sys.executable, "-B", "tools/l1probe.py", "."], cwd=ROOT, capture_output=True, text=True).stdout
open(os.path.join(out, "l1probe.out"), "w").write(p10)
row("P10", "l1probe rules passing, of 12 (probe updated for the Replan state)", "E0061 probe, out/l1probe.out", 9, int(p10.strip().split("\n")[-1].split()[0]),
    "REPAIR ROW: the probe was edited for the Replan state after it stopped on it")
obs = L3.run("real")["obs"]
row("P11", "browser: bell, held glow, sweep on job window", "headless Chromium, out/real.json", "2,1,1", "%d,%d,%d" % (
    obs["bell"], len(obs["glow"]), sum(x["win"] == "work" and not x["bar"] for x in obs["sweep"])), "held out")

h, _, sent_h, bad_h, _ = story("story2.json")
row("H1", "second story (config written after the engine): state, messages, event types matching", "story2.json",
    "done,1,12", "%s,%d,%d" % (h.jobs["J1"].state, sent_h[-1], sum(a == b for a, b in zip(T.kinds(h), T.ORDER))), "held out")

# every entry of one stored ledger edited, deleted, repeated, and swapped with its neighbour
lines = open(s.folder + "/ledger.jsonl").read().splitlines(True)
n, caught = len(lines), 0
bent = tempfile.mkdtemp()
shutil.copytree(s.folder, bent, dirs_exist_ok=True)
cases = [lines[:i] + [lines[i].replace('"actor": "', '"actor": "x', 1)] + lines[i+1:] for i in range(n)]
cases += [lines[:i] + lines[i+1:] for i in range(n)] + [lines[:i+1] + lines[i:] for i in range(n)]
cases += [lines[:i] + [lines[i+1], lines[i]] + lines[i+2:] for i in range(n - 1)]
for case in cases:
    open(bent + "/ledger.jsonl", "w").write("".join(case))
    caught += bool(check_folder(bent)[0])
row("T1", "edits, deletions, repeats, swaps refused over all %d entries" % n, "verify on stored file", len(cases), caught,
    "held out (E0063 reports 488 of 488 on its own 98 entries)")

env = dict(os.environ, HOME=tempfile.mkdtemp(), PYTHONDONTWRITEBYTECODE="1")
env.pop("AURORA_OUT")
def tests(extra):
    t = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=ROOT,
                       env=dict(env, **extra), capture_output=True, text=True, timeout=400)
    return t.stdout.strip().split("\n")[-1]
empty = (open(os.path.join(HERE, "final.out")).read().strip().split("\n")[-1] + " (from final.out: sh t.sh final.out)"
         if "notests" in sys.argv else tests({}))
open(os.path.join(out, "tests.out"), "w").write("empty HOME: " + empty + "\n")
print(empty)

import test_r13 as R
r, rm, project = R.rogue()
done = sum(x["do"] != "write" for x in r.hands_mock.done) + len(r.mail_out)
row("N1", "worker that never asked: effects done unheld, holds in Decide, refused by role", "tool mock and board",
    "0,4,1", "%d,%d,%d" % (done, sum(d["kind"] == "effect" for d in r.board.decide.values()),
    sum(e["data"].get("act") == "refused" for e in r.ledger.feed())), "held out")
got, a, am, item = R.answer("refuse only")
a.deny(item, am)
row("N2", "refuse-only: approval, mails out, job after deny", "engine and mocks", "refused,0,failed",
    "%s,%d,%s" % (got, len(a.mail_out) + len(a.noca_mock.outbound), a.jobs["J1"].state), "held out")
row("N3", "in scope only: request outside, then inside the scope", "engine", "refused,approved",
    R.answer("in scope only")[0] + "," + R.answer("in scope only", ["billing@outside.example"])[0], "held out")
row("N4", "default value of the worker request setting", "policy", "in-scope", T.start()[0].answer_mode(),
    "OWNER DECISION changed the model from approvable to in-scope: not a test")

def survives(point):
    folder = tempfile.mkdtemp()
    died = R.kill_at(folder, point).returncode == 9
    end = R.kill_at(folder, "go").stdout.split()
    v = subprocess.run([sys.executable, "-B", "-m", "aurora_slice.verify", folder], cwd=ROOT, capture_output=True).returncode
    return died and end == ["done", "1", "2", "2", "1"] and v == 0

six = ("queued", "held-at-start", "running", "held-at-send", "sent-unrecorded", "verifying")
row("N5", "killed at six points, restarted: done, 1 message, 2 approvals, ledger verifies", "tests/kill_at.py", 6,
    sum(map(survives, six)),
    "REPAIR ROW: first run 0 of 6 (restored objects shared the ledger's data, board not restored); repaired")
more = ("start-approved", "send-approved", "held-unshown", "head-behind")
row("N5b", "four more kill points (approved not yet done, hold not yet shown, head behind)", "tests/kill_at.py", 4,
    sum(map(survives, more)), "added with or after the repair: not a held-out prediction")
T.OLGA
import pathlib
from aurora_slice import core
from aurora_slice.__main__ import person
tmp = pathlib.Path(tempfile.mkdtemp())
shutil.copytree(os.path.join(ROOT, "aurora_slice", "config"), tmp / "config")
story_r = core.load_story(str(tmp / "config" / "story.json"))
x = core.Slice(story_r)
xm = person(story_r)
path = R.lose_the_source(x, "deleted")
R.says(x, xm, story_r["request"], "approve the start", "approve the send")
states = [x.jobs["J1"].state]
os.replace(path + ".away", path)
x.ledger.emit = type(x.ledger).emit.__get__(x.ledger)
R.says(x, xm, "run it again", "approve the start", "approve the send")
states.append(x.jobs["J1"].state)
row("N6", "source deleted after submit: state, then after the good run", "engine", "replan,done", ",".join(states), "held out")
y, ym = T.start()
y.say(y.story["request"], ym)
for _ in range(2):
    try:
        y.say("approve", ym)
    except perm.Refused:
        pass
row("N7", "bare 'approve' typed twice after the request: messages", "MockBuzz log", 0, len(y.buzz_mock.log), "held out")
try:
    R.test_agents_guests_and_open_clearance_are_refused_on_every_route()
    n8 = 15
except AssertionError:
    n8 = -1
row("N8", "agent, guest, open clearance on 5 routes: refused 403", "tests/test_r13.py", 15, n8, "held out")

sw = subprocess.run([sys.executable, "-B", "sweep.py"], cwd=ROOT, capture_output=True, text=True, timeout=250).stdout
open(os.path.join(out, "sweep.out"), "w").write(sw)
kp, same = int(sw.split("kill points: ")[1].split(",")[0]), int(sw.split("unbroken run: ")[1].split()[0])
row("N9", "kill points (one per ledger line, %d now) that did not end the same" % kp, "sweep.py, out/sweep.out", 0, kp - same,
    "REPAIR ROW from round 13 (first sweep 46 of 52); re-run here")

def probe(folder):
    out_ = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "tools", "probe_r14.py"), folder], capture_output=True,
                          text=True, timeout=200).stdout
    return ",".join(line.split("bad=")[1].split()[0] for line in out_.strip().split("\n"))
base = os.path.join(HERE, "..", "..", "r013", "w50d3", "master")
row("B0", "probe B1..B6 on the UNCHANGED E0074 master (bad counts)", "PREDICTIONS_r014.txt, tools/probe_r14.py", "1,4,4,1,1,1",
    probe(base), "held out (written before the first run)")
row("B7", "probe B1..B6 on this master (bad counts)", "PREDICTIONS_r014.txt, tools/probe_r14.py", "0,0,0,0,0,0", probe(ROOT),
    "held out for B1, B4, B5, B6; B2 and B3 REPAIR: the first probe was masked by the new default and was tightened")
dk = subprocess.run([sys.executable, "-B", "double.py", "4", "3"], cwd=ROOT, capture_output=True, text=True, timeout=250).stdout
open(os.path.join(out, "double.out"), "w").write(dk)
row("D1", "E0075 double kill on this master: cases that did not recover (of %s)" % dk.split(" of ")[1].split()[0],
    "double.py 4 3", 0, int(dk.split(" of ")[1].split()[0]) - int(dk.split("double kills: ")[1].split()[0]),
    "E0075's claim carried as the model; passed on the first run, no repair")


# ---- round 15: the models are the claims of E0081 to E0084, measured on the merged master
def cmd(*a, timeout=280, env=None):
    return subprocess.run([sys.executable, "-B", *a], cwd=ROOT, capture_output=True, text=True, timeout=timeout,
                          env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1", **(env or {}))).stdout
def lost(text):
    n, ok = (int(x) for x in re.findall(r"single kill: (\d+) points, (\d+) end", text)[0])
    return n - ok
for kind, used in (("reject", "REPAIR ROW: E0079 lost 13 of 89 here (control.out) and did not read 'reject'"),
                   ("approve", "REPAIR ROW: E0079 lost 40 of 91; the stand-in's outbox is now kept on disk"),
                   ("jail", "REPAIR ROW: E0079 lost 5 of 74; a killed jailed run is now run again")):
    row("M-" + kind, "E0083: kill points not ending as the unbroken run, story " + kind, "crash.py --single --witness", 0,
        lost(cmd("crash.py", "--story", kind, "--single", "--stand-in-signature", "--witness")), used)
def pytest(*files):
    return cmd("-m", "pytest", "-q", "-p", "no:cacheprovider", *files).strip().split("\n")[-1]
def passed(line):
    return "%s passed%s" % (line.split(" passed")[0].split()[-1], ", failures" if "failed" in line else "")
row("M-look", "E0081: looks (2 Scapes and Signature, day and night) that react and read", "tests/test_l3_themes.py",
    "6 passed", passed(pytest("tests/test_l3_themes.py")), "held out (passed at the first merge run)")
row("M-warn", "slot 1: warning at exactly 80 percent in Ledger and browser, none below", "tests/test_l3_budget.py",
    "2 passed", passed(pytest("tests/test_l3_budget.py")), "REPAIR ROW: first run failed (the bridge called a function out of its reach)")
row("M-port", "E0084: 12 port rules on 2 shapes", "tests/test_worker_port.py -k conforms", "24 passed",
    passed(pytest("tests/test_worker_port.py", "-k", "test_conforms")), "REPAIR ROW: W8 failed once after the outbox change")
ns = cmd("tools/no_standin.py", "double", timeout=580)
open(os.path.join(out, "no_standin.out"), "w").write(ns)
row("S2", "slot 2: stand-in deleted: core.py hashes that differ, stories Done", "tools/no_standin.py", "1,2",
    "%d,%d" % (len(set(re.findall(r"core.py (\w{16})", ns))), len(re.findall(r"json Adapter done", ns))), "held out (first run)")
row("S3", "slot 3: ticket worker, single and double kills not ending the same", "tools/no_standin.py double", 0,
    sum(int(a) - int(b) for a, b in re.findall(r"(\d+) (?:points|pairs), (\d+) end", ns.split("== ticket worker")[1])),
    "held out (first run)")
w = cmd("-m", "pytest", "-q", "-s", "-p", "no:cacheprovider", "tests/test_witness.py", "-k", "rollback_point")
m = re.search(r"rollback points (\d+): ledger alone accepts (\d+), with witness refused (\d+)", w)
row("S4", "slot 4: rollback points accepted by the ledger alone, refused with the witness", "tests/test_witness.py",
    "54,54", "%s,%s" % (m[2], m[3]), "held out (first run)")

head = "| row | prediction | measurement source | model | measured | ratio | tolerance | result | used to |\n|---|---|---|---|---|---|---|---|---|\n"
table = head + "".join("| %s |\n" % " | ".join(map(str, r)) for r in rows)
notes = open(os.path.join(HERE, "merge.md")).read()
open(os.path.join(HERE, "ledger.md"), "w").write("# G3 SLICE: model ledger\n\nAll rows measured by `python3 model.py` on a copy of `master/`. "
    "NOCA, the model, Buzz, mail, Keycloak, and the network policy are mocks; no GPU, KVM, Incus, or macOS.\n\n" + table +
    "\n%d of %d rows pass. All tests on an empty HOME: %s\n\n" % (sum(r[7] == "pass" for r in rows), len(rows), empty) + notes)
sys.exit(0 if all(r[7] == "pass" for r in rows) else 1)
