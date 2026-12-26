"""One planted break per clause; tests/test_worker_answer.py must notice each. cwd = a repaired copy."""
import os, shutil, subprocess, sys, tempfile
W, C, S = "aurora_slice/worker_answer.py", "aurora_slice/core.py", "aurora_contracts/settings.py"
B = [
 (S, '"default": "approvable"', '"default": "refuse-only"'),
 (S, '"scope": "workspace",\n    "adminOnly": True', '"scope": "me",\n    "adminOnly": False'),
 (S, '"options": ["approvable", "refuse-only", "in-scope"]', '"options": ["approvable", "refuse-only", "in-scope", "always"]'),
 (W, '    if mode == "approvable":', '    if mode != "refuse-only":'),
 (W, '    if mode == "in-scope":', '    if mode != "approvable":'),
 (W, 'if calls and all(_plain(c)', 'if calls and any(_plain(c)'),
 (W, 'json.dumps([call.get("tool"), call.get("args")]', 'json.dumps([call.get("tool")]'),
 (W, 'json.dumps([call.get("tool"), call.get("args")]', 'json.dumps([call.get("args")]'),
 (W, '            if why:\n', '            if False:\n'),
 (W, ' or op_name == "answer"):', '):'),
 (W, '                self.gate._approved.pop(approval, None)          # the yes does not stay usable\n', ''),
 (W, '                self.ledger.emit(', '                (lambda *a, **k: None)('),
 (C, '            if why:                                 # the item stays, so it can still be refused\n', '            if False:\n'),
 (C, '                self.ledger.emit("admin.action", approver.id, job.desktop, job=job.id,\n                                 data={"cat": "noca"', '                (lambda *a, **k: None)("admin.action", approver.id, job.desktop, job=job.id,\n                                 data={"cat": "noca"'),
 (C, 'self.plan[job.id]["calls"][item["request_id"]] = json.loads', 'self.plan[job.id]["calls"]["x"] = json.loads'),
 (C, '"scope": s.get("worker_scope", [])', '"scope": []'),
 (C, '            self.settings.set(worker_answer.KEY, p, value, src="ask")\n', '            pass\n'),
]
caught, missed = 0, []
for path, old, new in B:
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(".", d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        t = open(os.path.join(d, path)).read()
        if t.count(old) != 1:
            missed.append(("anchor", path, old[:70])); continue
        open(os.path.join(d, path), "w").write(t.replace(old, new))
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests/test_worker_answer.py"],
                           cwd=d, capture_output=True, text=True, timeout=100)
        if r.returncode: caught += 1
        else: missed.append(("survived", path, old[:70]))
print("caught %d of %d" % (caught, len(B)))
for m in missed: print("MISSED", m)
