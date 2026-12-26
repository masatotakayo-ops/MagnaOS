"""Break each contract on a copy and require the suite to FAIL (pytest exit 1, not a crash).
A mutant whose text is absent, repeated, or unchanged is itself an error and is not counted.
Usage: python3 -I mutants.py   (about 30 s, one job at a time)"""
import os, pathlib, shutil, subprocess, sys, tempfile
SRC = pathlib.Path(__file__).resolve().parent / "aurora_contracts"
P, A = "aurora_contracts/", "aurora_contracts/adapters/"
M = [  # (contract, file, old, new)
 ("job", P+"job.py", 'if checker in self.agents or not', 'if not'),
 ("job", P+"job.py", 'if not [e for e in evidence if e]:', 'if False:'),
 ("job", P+"job.py", 'self.steps = [s for s in self.steps if s["verified"]]', 'self.steps = []'),
 ("job", P+"job.py", 'if self.spent + money > self.money or', 'if'),
 ("events", P+"events.py", 'if quiet and name != "decision.needed":', 'if quiet:'),
 ("events", P+"events.py", ' or not self.verify(e["actor"], e["hash"], e["sig"])', ''),
 ("events", P+"events.py", '"message.post": ("tap", "unread-count"),', ''),
 ("settings", P+"settings.py", 'self.writers[s.owner](key, where, value)', 'pass'),
 ("settings", P+"settings.py", 'if key in self.locks and', 'if False and'),
 ("settings", P+"settings.py", 'return "********" if s.secret else value', 'return value'),
 ("permissions", P+"permissions.py", 'else min(best, cap)', 'else max(best, cap)'),
 ("permissions", P+"permissions.py", 'if t.verdict != "allow" or t.spent:', 'if t.verdict != "allow":'),
 ("permissions", P+"permissions.py", ' != (actor.id, desktop, component, op, digest(args)):', ' != (actor.id, desktop, component, op, r.args_digest):'),
 ("permissions", P+"permissions.py", 'if approver.kind != "person":', 'if False:'),
 ("permissions", P+"permissions.py", 'if order.index(h) > order.index(verdict):', 'if h != verdict:'),
 ("boundary", A+"base.py", '            self.gate.redeem(permit, actor, desktop, self.name, op, args)\n', ''),
 ("boundary", A+"base.py", 'if spec is None or spec.kind == "refuse":', 'if spec is None:'),
 ("agentverse", A+"agentverse.py", 'real = os.path.realpath(os.path.join(real_root, rel))', 'real = os.path.abspath(os.path.join(real_root, rel))'),
 ("agentverse", A+"agentverse.py", 'if home != desktop:', 'if root is None:'),
 ("noca", A+"noca.py", 'raise Denied("NOCA\'s own pause must stay on")', 'pass'),
 ("noca", A+"noca.py", '"response_recorded": "worker.released"}', '"response_recorded": "worker.released", "progress": "verify.pass"}'),
 ("openshell", A+"openshell.py", '"secret.reveal": refuse("RevealSecret", rpc("RevealSecret")),', '"secret.reveal": read("RevealSecret", rpc("RevealSecret")),'),
 ("freefall", A+"freefall.py", 'len(lines) != 1 ', 'len(lines) < 1 '),
 ("freefall", A+"freefall.py", 'if self.parse_verb(lines[0]) not in STEP_VERBS:', 'if False:'),
 ("skyfall", A+"skyfall.py", '"screenshot": read("screenshot", tool("screenshot", "Look at a picture")),', ''),
 ("hover", A+"hover.py", 'return VERDICTS.get(str(raw).lower(), "hold")', 'return VERDICTS.get(str(raw).lower(), "allow")'),
 ("buzz", A+"buzz.py", 'if args.get("type") not in ("stream", "forum"):', 'if False:'),
 ("buzz", A+"buzz.py", 'DM_CAP = 9', 'DM_CAP = 10'),
 ("livekit", A+"livekit.py", 'if not present or present - agreed:', 'if not present:'),
 ("keycloak", A+"keycloak.py", '"/users/{user-id}/logout"', '"/users/{user-id}/signout"'),
 ("tauri", A+"tauri.py", 'SHELL_PERMISSIONS = frozenset({', 'SHELL_PERMISSIONS = frozenset({"shell:allow-execute", '),
]
caught, bad = 0, []
for i, (c, f, old, new) in enumerate(M):
    text = (SRC / f).read_text()
    if text.count(old) != 1 or old == new:
        bad.append((i, c, "mutant does not apply")); continue
    with tempfile.TemporaryDirectory() as d:
        dst = pathlib.Path(d) / "pkg"
        shutil.copytree(SRC, dst)
        (dst / f).write_text(text.replace(old, new))
        env = {k: v for k, v in os.environ.items() if k != "AURORA_BENCH"}
        r = subprocess.run(["sh", str(dst / "run_tests.sh")], capture_output=True, text=True, env=env, timeout=60)
    ok = r.returncode == 1 and " failed" in r.stdout
    caught += ok
    if not ok:
        bad.append((i, c, "suite exit %d" % r.returncode))
    print("%-11s %-6s %s" % (c, "CAUGHT" if ok else "MISSED", r.stdout.strip().splitlines()[-1]))
print("contracts broken:", len({m[0] for m in M}), "| caught %d of %d" % (caught, len(M)), "| problems:", bad)
sys.exit(1 if bad else 0)
