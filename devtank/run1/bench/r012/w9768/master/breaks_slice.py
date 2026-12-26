"""Remove one rule at a time from a copy; the slice tests must notice each."""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
B = [
 ("core", "            self._show(h.item, job, \"Start the worker: %s\" % text, \"start\", start)", "            start(self.gate.approve(h.item[\"id\"], p))"),
 ("core", "            job.hold(job.agents[0], \"Send to %s\" % self.channel, kind=item[\"effect\"])\n", ""),
 ("core", "                job.submit(job.agents[0], text)\n", ""),
 ("core", "        ok = len(new) == 1 and len(same) == 1 and said", "        ok = True"),
 ("core", "        facts = dict(self.noca_mock.source(), supplier=self.story[\"supplier\"])", "        facts = dict({\"item\": \"solder paste\", \"line\": 3, \"days_late\": 4}, supplier=self.story[\"supplier\"]) if self.story[\"file\"].startswith(\"line3\") else dict(self.noca_mock.source(), supplier=self.story[\"supplier\"])"),
 ("core", "        if job and job.state != d[\"state\"]:          # a cancelled job's item mints no token", "        if False:"),
 ("core", "        if not perm.may_approve(approver, d[\"owner\"], d[\"effect\"], d[\"desktop\"]):", "        if False:"),
 ("core", "                         data={\"id\": item_id, \"outcome\": \"denied\", \"by\": approver.id})", "                         data={\"id\": item_id, \"outcome\": \"approved\", \"by\": approver.id})"),
 ("core", "                    self.gate._approved.pop(approval, None)      # an unused yes does not stay usable\n                    self._propose(job_id, text)      # hold again, with a new Decide item\n", ""),
 ("core", "                self._announce_all()\n", ""),
 ("core", "        if len(self.board.decide) != 1:", "        if not self.board.decide:"),
 ("core", "        m = re.fullmatch(r\"(?:approve|yes,? send it|go ahead)(?: (d\\d+))?\", t, re.I)", "        m = re.search(r\"approve(?: (d\\d+))?\", t, re.I)"),
 ("core", "        for name in mocks.MOCKED:", "        for name in mocks.MOCKED[1:]:"),
 ("core", "        return egress.fence(self.airgapped(), ", "        return egress.fence(False, "),
 ("core", "            for wanted in asks:\n                self._handoff(job, wanted)\n", "            for wanted in asks:\n                self.mail_out.append(wanted)\n"),
 ("core", "        if self.ledger.events:\n", "        if False:\n"),
 ("core", "        if not perm.may_approve(p, job.asked_by, \"send\", job.desktop):", "        if False:"),
 ("core", "            self._drop(i)\n\n    # ---- Checker", "            pass\n\n    # ---- Checker"),
 ("core", "        ok = len(new) == 1 and len(same) == 1 and said", "        ok = said"),
 ("egress", "    elif event in SPAWN:", "    elif False:"),
 ("egress", "NET = {\"socket.connect\": 1, \"socket.sendto\": 1,", "NET = {\"socket.connect\": 1,"),
 ("mocks", "            if t[\"answer\"] == \"approve\":", "            if True:"),
 ("server", "                return self._say_no(401, e)", "                p = perm.Principal(\"lena\", \"Member\", desktops=frozenset({desktop}))"),
 ("server", "                return self._say_no(403, e)\n", "                pass\n"),
 ("server", "        def do_GET(self):\n            u = urlparse(self.path)\n            p = self._who()\n            if p is None:\n                return\n", "        def do_GET(self):\n            u = urlparse(self.path)\n"),
 ("ledger", "            self.commit(actor, \"before \" + event_type)     # the change is on record before its event\n", ""),
 ("ledger", "        ts = ts or time.time()\n", ""),
 ("ledger", "    if len({k for k, _ in pairs}) != len(pairs):", "    if False:"),
 ("ledger", "            if set(e) != set(events.FIELDS):", "            if False:"),
 ("core", "        self.ledger.commit(\"aurora\", \"end of operation\")\n", ""),
 ("base", "            if op.effect != \"read\":\n                self.ledger.emit(\"admin.action\", p.id, desktop,\n                                 data={\"cat\": self.component, \"act\": op_name + \" failed\",", "            if False:\n                self.ledger.emit(\"admin.action\", p.id, desktop,\n                                 data={\"cat\": self.component, \"act\": op_name + \" failed\","),
 ("job", "(\"verifying\", \"worker.done\")", "(\"verifying\", None)"),
]
PATH = {"base": "aurora_contracts/adapters/base.py", "job": "aurora_contracts/job.py"}

def main():
    caught, missed = 0, []
    for i, (mod, old, new) in enumerate(B):
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(HERE, d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
            path = os.path.join(d, PATH.get(mod, "aurora_slice/%s.py" % mod))
            text = open(path).read()
            if text.count(old) != 1:
                missed.append((i, mod, "anchor", old[:60])); continue
            open(path, "w").write(text.replace(old, new))
            p = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests/test_slice.py", "tests/test_slice_carried.py"],
                               cwd=d, capture_output=True, text=True, timeout=200)
            if p.returncode:
                caught += 1
            else:
                missed.append((i, mod, "survived", old[:60]))
    print("caught %d of %d" % (caught, len(B)))
    for m in missed:
        print("MISSED", m)
    return 1 if missed else 0

if __name__ == "__main__":
    sys.exit(main())
