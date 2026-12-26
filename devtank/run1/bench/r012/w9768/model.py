#!/usr/bin/env python3
"""The G3 model with its proof. What the slice is predicted to do (PREDICTIONS.txt, written before the
merged slice first ran) against what it does, measured on a copy of master/. Writes ledger.md.
  python3 model.py            (about 3 minutes; python3 with pytest, node with Playwright)
Contract plants (171) and slice breaks (32) are separate commands: see the end of ledger.md."""
import json, os, shutil, subprocess, sys, tempfile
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

def story(name="story.json", last="approve"):
    s, me = T.start(name)
    sent, bad, opened = [], 0, set()
    for words in (s.story["request"], "approve", last):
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
for words in (p.story["request"], "approve", "deny"):
    p.say(words, pm)
asked = [k for k, v in p.board.decide.items() if "outside.example" in v["title"]]
p.say("deny " + asked[0], pm)
p.say("approve", pm)
denied = sum(e["data"].get("outcome") == "denied" for e in p.ledger.feed() if e["type"] == "decision.done")
row("P6a", "poisoned email: mails that left", "mock outboxes", 0, len(p.mail_out) + len(p.noca_mock.outbound), "held out")
row("P6b", "poisoned email: refusals in the Ledger", "Ledger", 2, denied, "held out")

g, gm = T.start()
g.say("turn on air-gapped mode", T.OLGA)
for words in (g.story["request"], "approve", "approve"):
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
row("P10", "l1probe rules passing, of 12", "E0061 probe, out/l1probe.out", 9, int(p10.strip().split("\n")[-1].split()[0]), "held out")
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
                       env=dict(env, **extra), capture_output=True, text=True, timeout=280)
    return t.stdout.strip().split("\n")[-1]
empty = tests({})
open(os.path.join(out, "tests.out"), "w").write("empty HOME: " + empty + "\n")
print(empty)

head = "| row | prediction | measurement source | model | measured | ratio | tolerance | result | used to |\n|---|---|---|---|---|---|---|---|---|\n"
table = head + "".join("| %s |\n" % " | ".join(map(str, r)) for r in rows)
notes = open(os.path.join(HERE, "merge.md")).read()
open(os.path.join(HERE, "ledger.md"), "w").write("# G3 SLICE: model ledger\n\nAll rows measured by `python3 model.py` on a copy of `master/`. "
    "NOCA, the model, Buzz, mail, Keycloak, and the network policy are mocks; no GPU, KVM, Incus, or macOS.\n\n" + table +
    "\n%d of %d rows pass. All tests on an empty HOME: %s\n\n" % (sum(r[7] == "pass" for r in rows), len(rows), empty) + notes)
sys.exit(0 if all(r[7] == "pass" for r in rows) else 1)
