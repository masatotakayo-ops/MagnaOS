"""Remove one rule at a time from a copy; the slice tests must notice each."""
import concurrent.futures as cf, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
B = [
 ('core', '                self._answer_worker(item_id, d, approver, "deny")\n', '                self.bridges[job.id].decide(item_id, approver, decision="deny")\n                self._drop(item_id)\n                self._after_worker(job)\n'),
 ('core', '            self._answer_worker(item_id, d, approver, "approve")\n', '            self.bridges[job.id].decide(item_id, approver, decision="approve")\n            self._drop(item_id)\n            self._after_worker(job)\n'),
 ('core', '        for i in [i for i in self.gate.pending if i not in self.board.announced and i not in theirs]:', '        for i in [i for i in self.gate.pending if i not in self.board.announced]:'),
 ('core', '            hands.run(self, job.id, code)\n            x["ran_code"] = True', '            x["ran_code"] = True\n            hands.run(self, job.id, code)'),
 ('core', '(?:deny|refuse|reject|do not send it)', '(?:deny|refuse|do not send it)'),
 ('mocks', '            self.outbound += kept["outbound"]\n', ''),
 ('core', '            self._show(h.item, job, "Start the worker%s: %s" % (again, self.plan[job.id]["text"]), "start",\n                       {"do": "start", "again": bool(again)})', '            tok = self.gate.approve(h.item["id"], p)\n            self.noca.call(p, "run", job.desktop, self._args(job), approval=tok)\n            self.bridges[job.id].pull(); self._after_worker(job)'),
 ('core', '                job.hold(job.agents[0], "Send to %s" % self.channel, kind=h.item["effect"])', '                pass'),
 ('core', '            job.submit(job.agents[0], args["text"])\n', '            pass\n'),
 ('core', '        ok = len(new) == 1 and len(same) == 1 and said', '        ok = True'),
 ('core', '        facts = dict(self.source(), supplier=self.story["supplier"])', '        facts = dict({"item": "solder paste", "line": 3, "days_late": 4}, supplier=self.story["supplier"]) if self.story["file"].startswith("line3") else dict(self.source(), supplier=self.story["supplier"])'),
 ('core', '            facts = dict(self.source(), supplier=', '            facts = dict(self.noca_mock.source(), supplier='),
 ('core', '        getattr(self.noca_mock, "keep", lambda _: None)(world)', '        self.noca_mock.keep(world)'),
 ('mocks', '        if cmd in ("respond", "resume") and self.tasks[task]["status"] in', '        if False and self.tasks[task]["status"] in'),
 ('core', '        if job and job.state != d["state"]:          # a cancelled job\'s item mints no token', '        if False:'),
 ('core', '        d, job = self._decidable(item_id)\n        if not perm.may_approve(approver, d["owner"], d["effect"], d["desktop"]):', '        d, job = self._decidable(item_id)\n        if False:'),
 ('core', '        self._decided(item_id, d, approver, "denied", {"do": "deny"})', '        self._decided(item_id, d, approver, "approved", {"do": "deny"})'),
 ('core', '                self.gate._approved.pop(x["token"], None)      # an unused yes does not stay usable\n                del self.doing[key]\n                self._propose(job.id, args["text"])      # hold again, with a new Decide item\n', ''),
 ('core', '                self._announce_all()\n', ''),
 ('core', '        if len(self.board.decide) != 1:', '        if not self.board.decide:'),
 ('core', '        m = re.fullmatch(r"(?:approve (d\\d+)|(?:approve )?(start the worker)|approve the (start|send|request)"\n                         r"|(?:approve )?send it to (.+))", t, re.I)', '        m = re.search(r"approve(?: (d\\d+))?()()()", t, re.I)'),
 ('core', '        for name in mocks.MOCKED:', '        for name in mocks.MOCKED[1:]:'),
 ('core', '        return egress.fence(self.airgapped(), ', '        return egress.fence(False, '),
 ('core', '            for wanted in asks:\n                self._handoff(job, wanted)\n', '            for wanted in asks:\n                self.mail_out.append(wanted)\n'),
 ('core', '        if not fresh and saved.get("slice.story") != mark:', '        if False:'),
 ('core', '        if not perm.may_approve(p, job.asked_by, "send", job.desktop):', '        if False:'),
 ('core', '            self._drop(i)\n\n    # ---- Checker', '            pass\n\n    # ---- Checker'),
 ('core', '        ok = len(new) == 1 and len(same) == 1 and said', '        ok = said'),
 ('egress', '    elif event in SPAWN:', '    elif False:'),
 ('egress', 'NET = {"socket.connect": 1, "socket.sendto": 1,', 'NET = {"socket.connect": 1,'),
 ('mocks', '            if t["answer"] == "approve":', '            if True:'),
 ('server', '                return self._say_no(401, e)', '                p = perm.Principal("lena", "Member", desktops=frozenset({desktop}))'),
 ('server', '                return self._say_no(403, e)\n', '                pass\n'),
 ('server', '        def do_GET(self):\n            u = urlparse(self.path)\n            p = self._who()\n            if p is None:\n                return\n', '        def do_GET(self):\n            u = urlparse(self.path)\n'),
 ('ledger', '            self.commit(actor, "before " + event_type)     # the change is on record before its event\n', ''),
 ('ledger', '        ts = ts or time.time()\n', ''),
 ('ledger', '    if len({k for k, _ in pairs}) != len(pairs):', '    if False:'),
 ('ledger', '            if set(e) != set(events.FIELDS):', '            if False:'),
 ('core', '        self.ledger.commit("aurora", "end of operation")\n', ''),
 ('base', '            if op.effect != "read":\n                self.ledger.emit("admin.action", p.id, desktop,\n                                 data={"cat": self.component, "act": op_name + " failed",', '            if False:\n                self.ledger.emit("admin.action", p.id, desktop,\n                                 data={"cat": self.component, "act": op_name + " failed",'),
 ('job', '("verifying", "worker.done")', '("verifying", None)'),
 ('core', '            request = dict(request, payload=dict(request["payload"], question=title))\n', '            pass\n'),
 ('core', '        if m[4] and channel_of(m[4]) != self.channel:', '        if False:'),
 ('core', '        if len(found) != 1:\n            raise', '        if not found:\n            raise'),
 ('egress', '         "ctypes.dlopen", "ctypes.dlsym")', '         )'),
 ('server', '                if p.kind != "person":       # E0071: agents have no browser\n                    raise', '                if False:\n                    raise'),
 ('server', 'perm.check(p, "read", desktop, data_class="internal")', 'perm.check(p, "read", desktop)'),
 ('desk', '        if op.name == "write" and not self.inside(args["path"]):', '        if False:'),
 ('desk', 'Op("delete", "delete",', 'Op("delete", "write",'),
 ('core', '        if tool == "write" and not self.desk.inside(str(args.get("path", ""))):', '        if False:'),
 ('core', '            self.ledger.emit("admin.action", self.agent_of(job).id, job.desktop, job=job.id,\n                             data={"cat": "worker", "act": "refused", "obj": tool})\n', ''),
 ('core', '        if not self.approvable(item_id):\n            perm.signed_in', '        if False:\n            perm.signed_in'),
 ('core', '            self.bridges[job.id]._call("stop")\n', ''),
 ('core', '        if not sent and job.state == "running":', '        if job.state == "running":'),
 ('core', '            self._run(i, resumed=True)\n', '            pass\n'),
 ('core', '            if job.state in ENDED or job.state == "replan" or asked:', '            if job.state in ENDED or job.state == "replan":'),
 ('core', '        saved = json.loads(json.dumps(replay(self.ledger.events)))', '        saved = replay(self.ledger.events)'),
 ('core', '        self.ledger.record = False\n        try:\n            token', '        try:\n            token'),
 ('ledger', '            if problems and behind_by_one(folder, self.events, problems):', '            if problems:\n                problems = problems\n            if False:'),
 ('job', '("verifying", "fail"): ("replan", "verify.fail")', '("verifying", "fail"): ("running", "verify.fail")'),
 ('job', '        if not perm.may_approve(person, self.asked_by, "send", self.desktop):', '        if False:'),
 ('core', '        except (OSError, ValueError, KeyError, TypeError):\n            said = False', '        except ZeroDivisionError:\n            said = False'),
 ('core', '            said = bool(new and wanted) and all(wanted) and all(', '            said = bool(new) and all('),
 ('core', '            seen = []\n        new', '            raise\n        new'),
 ('core', '            self._must_afford(job)          #', '            pass          #'),
 ('core', ' and perm.may_approve(approver, d["owner"], d["effect"], d["desktop"]):\n            self._must', ':\n            self._must'),
 ('core', 'job.spend(cost, desktop=desktop, ref=key)', 'job.spend(ref=key)'),
 ('core', 'job.spend(cost, desktop=desktop, ref=key)', 'job.spend(cost, ref=key)'),
 ('core', 'job.spend(cost, desktop=desktop, ref=key)', 'job.spend(cost, desktop=desktop, ref=job.id)'),
 ('core', 'if j is not job and j.desktop == job.desktop)', 'if False)'),
 ('core', 'warn_at=warn)', 'warn_at=0.8)'),
 ('core', 'float(self.story.get("job_budget", 120))', '120.0'),
 ('core', '            self.ledger.emit("policy.block", "aurora", job.desktop, job=job.id,\n                             data={"id": job.id, "rule": str(why)})\n', ''),
 ('core', '                self._drop_dead()\n', ''),
 ('core', '            if job.state in ("cancelled", "failed"):\n                raise perm.Refused("that job is over")', '            pass'),
 ('core', '            if old == spec and i in self.board.decide:', '            if False:'),
 ('core', '            if "real" in spec and', '            if False and'),
 ('core', '        code = getattr(self.noca_mock, "code", None)', '        code = None'),
 ('core', '            if self.answer_mode() != "refuse-only":', '            if True:'),
 ('hands', '["unshare", "--net", ', '["unshare", '),
 ('hands', '            if len(replies) == 50:', '            if False:'),
 ('hands', '    egress._here.refused = None ', '    egress._here.refused = before '),
 ('worker_answer', '        if calls and all(_plain(c) in allowed for c in calls):', '        if calls:'),
 ('worker_answer', '            if why:\n', '            if False:\n'),
 ('settings', '"adminOnly": True, "default": "in-scope"', '"adminOnly": True, "default": "approvable"'),
]
PATH = {"base": "aurora_contracts/adapters/base.py", "job": "aurora_contracts/job.py", "settings": "aurora_contracts/settings.py"}

def one(x):
    i, (mod, old, new) = x
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(HERE, d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        path = os.path.join(d, PATH.get(mod, "aurora_slice/%s.py" % mod))
        text = open(path).read()
        if text.count(old) != 1:
            return (i, mod, "anchor", old[:60])
        open(path, "w").write(text.replace(old, new))
        try:
            p = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests/test_slice.py",
                                "tests/test_slice_carried.py", "tests/test_r13.py", "tests/test_job.py",
                                "tests/test_evidence.py", "tests/test_budget.py", "tests/test_hands.py", "tests/test_worker_answer.py",
                                "tests/test_conformance.py", "tests/test_worker_port.py", "tests/test_r14_crash.py"],
                               cwd=d, capture_output=True, text=True, timeout=200)
        except subprocess.TimeoutExpired:
            return None
        return None if p.returncode else (i, mod, "survived", old[:60])

def main(argv):
    first, last = (int(a) for a in argv) if argv else (0, len(B))
    part = list(enumerate(B))[first:last]
    with cf.ThreadPoolExecutor(3) as ex:
        missed = [r for r in ex.map(one, part) if r]
    print("caught %d of %d" % (len(part) - len(missed), len(part)))
    for m in missed:
        print("MISSED", m)
    return 1 if missed else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
