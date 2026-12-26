"""Plant each break in a copy of restore.py; it is caught if the restart tests or the kill sweep fail."""
import os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
BREAKS = [
    ("send without reading the group back", 'if job.state in ("running", "held") and not there:', 'if job.state in ("running", "held"):'),
    ("the answer is never written down", 'self.keep["go"][item_id] = dict(spec, verb=verb, by=who(p))\n', 'self.keep["go"][item_id] = dict(spec, verb=verb, by=who(p))\n        self.ledger.watched["keep"] = lambda: {}\n'),
    ("a spent yes is not re-armed", 'self.gate._approved[token] = (g["digest"], g["requester"], g["desktop"])', 'pass'),
    ("a hold already announced is forgotten", 'shown |= {e["data"]["id"]', 'shown |= set() and {e["data"]["id"]'),
    ("the worker path releases the send hold", 'and not bridge.open and not bridge.draft:', 'and not bridge.open:'),
    ("no healing of the head", '        heal(folder)\n', ''),
    ("lost events are not said again", '            self._repair_events(job)\n', ''),
    ("the gate numbers holds from 1 again", 'obj._n = itertools.count', 'obj._unused = itertools.count'),
    ("approvals come back as lists", 'k: tuple(v) for k, v in was["_approved"]', 'k: v for k, v in was["_approved"]'),
    ("settings are not refilled", 'obj.values = {tuple', 'obj.unused = {tuple'),
    ("no lock against a second process", 'fcntl.flock(self._lock, fcntl.LOCK_EX | fcntl.LOCK_NB)', 'pass'),
    ("steps are not read again", 'bridge.cursor, bridge.seen_steps = 0, list(bridge.seen_steps)[:len(job.steps)]', 'pass'),
    ("asks already in Decide are not remembered", 'self.keep["handed"]["%s %s %s" % (job_id, wanted["to"], wanted["body"])] = item["id"]', 'pass'),
    ("mail is tried again", 'if item_id in self.keep["mailed"]:', 'if False:'),
    ("a lost worker request is not pulled again", 'elif job.state == "held" and not bridge.draft:', 'elif False:'),
    ("an ask with no job yet is dropped", '                self.ask(a["text"], p, a["desktop"])\n', ''),
    ("half a first line is kept", '        os.remove(path)                        # died inside the very first entry\n', ''),
]

def main():
    caught = 0
    for name, old, new in BREAKS:
        with tempfile.TemporaryDirectory() as tmp:
            copy = os.path.join(tmp, "m")
            shutil.copytree(HERE, copy, ignore=shutil.ignore_patterns("__pycache__", "x*", "*.out"))
            path = os.path.join(copy, "aurora_slice", "restore.py")
            src = open(path).read()
            assert src.count(old) == 1, name
            open(path, "w").write(src.replace(old, new))
            env = dict(os.environ, PYTHONPATH=copy)
            by = None
            for label, cmd in (("tests", ["-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests/test_restart.py"]),
                               ("sweep", ["crash.py", "--first"])):
                p = subprocess.run([sys.executable, "-B", *cmd], cwd=copy, env=env, capture_output=True, text=True, timeout=280)
                if p.returncode:
                    by = label
                    break
            caught += bool(by)
            print("%-45s %s" % (name, "caught by " + by if by else "SURVIVED"), flush=True)
    print("%d of %d caught" % (caught, len(BREAKS)))
    return 0 if caught == len(BREAKS) else 1

if __name__ == "__main__":
    sys.exit(main())
