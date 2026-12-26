"""Each plant must make tests/test_worker_requests.py fail. Run from the changed copy."""
import shutil, subprocess, sys, tempfile
C, S = "aurora_slice/core.py", "aurora_contracts/settings.py"
PLANTS = [
 (C, "        self._may_say_yes(item_id, d, approver)\n", ""),
 (C, 'if mode == "approvable":', 'if mode != "refuse-only":'),
 (C, "and all(exact(c) in allowed for c in calls)", "and any(exact(c) in allowed for c in calls)"),
 (C, 'json.dumps([c.get("tool"), c.get("args")], sort_keys=True)', 'c.get("tool")'),
 (C, 'if mode == "in-job-scope" and', 'if mode != "approvable" and'),
 (C, 'h.item.update(for_job=job.id, calls=[{"tool": "mail_send", "args": dict(args)}])', 'pass'),
 (C, "for_job=job.id, ", ""),
 (C, 'for c in self.board.scope.get(job_id, [])', 'for c in self.story.get("scope", [])'),
 (C, '        self.ledger.emit("admin.action", approver.id, d["desktop"], job=job_id,\n                         data={"cat": "noca", "act": "approve.refused", "obj": item_id, "src": mode})\n', ""),
 (C, ',\n            "board.scope": {k: list(v) for k, v in self.board.scope.items()}}', "}"),
 # adminOnly alone is not planted: a workspace-scope setting needs an admin anyway (equivalent change)
 (S, '"scope": "workspace",\n                           "adminOnly": True', '"scope": "me",\n                           "adminOnly": False'),
 (S, '"default": "approvable"', '"default": "refuse-only"'),
]
caught = 0
for n, (rel, old, new) in enumerate(PLANTS, 1):
    with tempfile.TemporaryDirectory() as t:
        shutil.copytree(".", t + "/c", ignore=shutil.ignore_patterns("__pycache__"))
        p = t + "/c/" + rel; src = open(p).read()
        assert src.count(old) == 1, ("plant does not apply", n, old)
        open(p, "w").write(src.replace(old, new))
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider",
                            "tests/test_worker_requests.py"], cwd=t + "/c", capture_output=True, text=True)
        caught += r.returncode == 1
        if r.returncode != 1:
            print("NOT CAUGHT", n, old, r.returncode)
print("%d of %d plants caught" % (caught, len(PLANTS)))
sys.exit(caught != len(PLANTS))
