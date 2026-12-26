"""Break each contract on purpose and require the suite to fail. Usage: mutate.py  (works on a temp copy)"""
import os, shutil, subprocess, sys, tempfile
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = "aurora_contracts/"; A = P + "adapters/"
MUTANTS = {
 "job": [(P+"job.py", "if checker in self.agents:", "if False:"),
         (P+"job.py", "if ok and not evidence:", "if False:"),
         (P+"job.py", "self.steps = [s for s in self.steps if s.verified]", "pass"),
         (P+"job.py", "if not perm.may_approve(approver, self.asked_by, self.held_effect, self.desktop):", "if False:"),
         (P+"job.py", "if m > self.budget_money or r > self.budget_requests:", "if False:"),
         (P+"job.py", "used > 0.8", "used > 0.95"),
         (P+"job.py", 'MOVES[(_s, "cancel")] = ("cancelled", "job.cancelled")', 'MOVES[(_s, "cancel")] = ("cancelled", None)')],
 "events": [(P+"events.py", "if spec is None:", "if False:"),
         (P+"events.py", 'e["prev"] != prev or ', ""),
         (P+"events.py", "return head is None or prev == head", "return True"),
         (P+"events.py", ' or event_type == "decision.needed"', ""),
         (P+"events.py", "or not self.verify(e[\"actor\"], _body(e), e[\"sig\"])", ""),
         (P+"data/events.json", '"worker.held": {', '"worker.hold": {')],
 "settings": [(P+"settings.py", 'if p.role not in BOSSES or (s["scope"] in PERSONAL and value != lk["value"]):', 'if False:'),
         (P+"settings.py", 'if p.role not in BOSSES or (s["scope"]', 'if not _admin or (s["scope"]'),
         (P+"settings.py", '(s["scope"] in PERSONAL and value != lk["value"])', 'False'),
         (P+"settings.py", 'if lk:\n            self.locks[key]', 'if False:\n            self.locks[key]'),
         (P+"settings.py", 'return self.locks[key]["value"]', 'pass'),
         (P+"settings.py", 'return self.values.get((key, where), s["default"])', 'return self.values.get((key, where))'),
         (P+"settings.py", 'return self.set(key, p, s["default"], desktop)', 'return None'),
         (P+"settings.py", 'if s["lock"] == "company"}', 'if False}'),
         (P+"settings.py", '{} if personal else', '{} if False else'),
         (P+"settings.py", 'self.locks = {k: dict(v) for k, v in state["locks"].items()}', 'self.locks = {}'),
         (P+"settings.py", '            self.save(self.state())', '            pass'),
         (P+"settings.py", 'p.kind != "person" or ', ''),
         (P+"settings.py", 'where not in p.desktops | p.admin_of', 'False'),
         (P+"settings.py", 'if p is None or p.role not in BOSSES:', 'if False:'),
         (P+"settings.py", 'or p.role not in BOSSES:\n            raise perm.Refused("only an admin unlocks")', ':\n            raise perm.Refused("only an admin unlocks")'),
         (P+"settings.py", '"by": p.id}\n        self._persist()', '"by": p.id}'),
         (P+"data/settings.json", '"default": "2 years"', '"default": "1 year"'),
         (P+"data/settings.json", '"lock": "company"', '"lock": null'),
                  (P+"settings.py", "            self.writers[owner](key, value)", "            pass"),
         (P+"settings.py", 'if p.kind == "agent":', "if False:"),
         (P+"settings.py", 'if (s["adminOnly"] or scope in ("workspace", "desktop")) and not admin:', "if False:"),
         (P+"settings.py", "if self.values.get(slot) != _new:", "if False:"),
         (P+"data/settings.json", '"key": "me.passkey"', '"key": "me.pass"')],
 "permissions": [(P+"permissions.py", "if p is None or not p.authenticated:", "if p is None:"),
         (P+"permissions.py", 'if p.role != "Owner" and desktop not in p.desktops and desktop not in p.admin_of:', "if False:"),
         (P+"permissions.py", "now >= p.expires", "now > p.expires"),
         (P+"permissions.py", "if rank(data_class) > rank(p.clearance):", "if False:"),
         (P+"permissions.py", 'or approver.kind != "person"', ""),
         (P+"permissions.py", '"send", "delete", "pay", "access", "credential", "outside_write"})\nNEVER', '"delete", "pay", "access", "credential", "outside_write"})\nNEVER'),
         (P+"gate.py", "self._approved.pop(approval, None)", "self._approved.get(approval)"),
         (P+"gate.py", "return max(ours, theirs, key=_ORDER.get)", "return theirs")],
 "adapter base": [(A+"base.py", "if op is None:", "if op is None and False:"),
         (A+"base.py", "self.gate.pass_through(p,", "(lambda *a, **k: None)(p,")],
 "agentverse": [(A+"agentverse.py", "base = os.path.realpath(root)\n    full = os.path.realpath(", "base = os.path.realpath(root)\n    full = os.path.abspath("),
         (A+"agentverse.py", '("DELETE", "/api/projects/{name}")', '("DELETE", "/api/project/{name}")'),
         (A+"agentverse.py", '("name", "session", "content")', '("name", "session", "text")'),
         (A+"agentverse.py", '("message",)),', '("message", "remember")),')],
 "noca": [(A+"noca.py", '["noca-agent", op.name]', '["noca-agent", op.name, "--approve-tools"]'),
         (A+"noca.py", 'Op("run", "outside_write"', 'Op("run", "write"')],
 "openshell": [(A+"openshell.py", 'Op("exec", "outside_write"', 'Op("exec", "write"'),
         (A+"openshell.py", '"list": "ListSandboxes"', '"list": "ListSandbox"')],
 "freefall": [(A+"freefall.py", "len(lines) != 1 or", "len(lines) < 1 or"),
         (A+"freefall.py", ' or ";" in line', ""),
         (A+"freefall.py", 'Op("stop", "write", "freefall.freefall_stop", "Stop on my screen"),', 'Op("stop", "write", "freefall.freefall_stop", "Stop on my screen"),\n        Op("run_task", "write", "freefall.freefall_act", "Do it all", ("goal",)),')],
 "skyfall": [(A+"skyfall.py", '("press", ("keys",), ())', '("press", ("key",), ())'),
         (A+"skyfall.py", '_READ = ("look", "screenshot")', '_READ = ("look", "screenshot", "click")')],
 "hover": [(A+"hover.py", '"Confirm": HOLD', '"Confirm": ALLOW'),
         (A+"hover.py", "            return BLOCK", "            return ALLOW")],
 "buzz": [(A+"buzz.py", '("stream", "forum")', '("stream", "forum", "group")'),
         (A+"buzz.py", "<= 8", "<= 9"),
         (A+"buzz.py", '"bot" if', '"member" if')],
 "livekit": [(A+"livekit.py", 'args["permission"].get("hidden")', "False"),
         (A+"livekit.py", "livekit.RoomService/", "livekit.Rooms/")],
 "keycloak": [(A+"keycloak.py", "/users/{user}/logout", "/users/{user}/sign-out"),
         (A+"keycloak.py", 'safe=""', 'safe="/"')],
 "tauri": [(A+"tauri.py", '"emit": "core:event:allow-emit"}', '"emit": "core:event:allow-emit", "sh": "shell:allow-execute"}'),
         (A+"tauri.py", '"windows": ["main"]', '"windows": ["*"]')],
}
def suite(root):
    return subprocess.run([sys.executable, "-B", "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", "tests"],
                          cwd=root, capture_output=True, env={k: v for k, v in os.environ.items() if not k.startswith("AURORA_")}).returncode
survived = total = 0
with tempfile.TemporaryDirectory() as tmp:
    root = os.path.join(tmp, "m"); shutil.copytree(SRC, root)
    assert suite(root) == 0, "the unchanged copy must pass"
    for name, mutants in MUTANTS.items():
        alive = []
        for path, old, new in mutants:
            full = os.path.join(root, path); text = open(full).read()
            assert old in text, "mutant no longer applies: %s %r" % (path, old)
            open(full, "w").write(text.replace(old, new, 1))
            code = suite(root)
            open(full, "w").write(text)
            total += 1
            if code != 1: alive.append((path, old, code))
        survived += len(alive)
        print("%-13s caught %d of %d" % (name, len(mutants) - len(alive), len(mutants)), *alive)
print("TOTAL caught %d of %d" % (total - survived, total))
sys.exit(bool(survived))
