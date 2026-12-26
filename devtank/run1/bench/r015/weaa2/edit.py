import sys, os
root = sys.argv[1]
def sub(path, old, new, n=1):
    p = os.path.join(root, path); t = open(p).read()
    assert t.count(old) == n, (path, old, t.count(old))
    open(p, "w").write(t.replace(old, new))
c = "aurora_slice/core.py"
sub(c, "from . import egress, hands, mocks, restore, worker_answer\n", "from . import egress, hands, mocks, restore, worker, worker_answer\n")
sub(c, '        self.noca_mock = mocks.MockNoca(self.story["folder"], self.story)\n', '')
sub(c, '        self.noca_mock.keep(world)\n', '')
sub(c, '        self.noca_mock.hands = self._hands\n', '        transport = worker.connect(self.story, world, self._hands, functools.partial(hands.run, self))\n        self.noca_mock = transport       # a handle for tests; no line of the slice reads it\n')
sub(c, 'worker_answer.PolicedNoca(self.noca_mock, self.gate', 'worker_answer.PolicedNoca(transport, self.gate')
sub(c, '''        code = getattr(self.noca_mock, "code", None)    # a stand-in worker that runs code of its own
        if code and not x.get("ran_code"):
            x["ran_code"] = True
            hands.run(self, job.id, code)
''', '')
sub(c, '''    # ---- Checker
    def verify''', '''    # ---- Checker
    def source(self):
        """AURORA's own read of the story's file. Never the worker's: it is what is being checked."""
        with open(os.path.join(self.story["folder"], self.story["file"])) as f:
            return json.load(f)

    def verify''')
sub(c, 'facts = dict(self.noca_mock.source(), supplier=', 'facts = dict(self.source(), supplier=')
sub(c, '    @operation\n    def _setting(self, text, p):', '''    def worker_sent(self):
        """Mails the worker says it sent itself, asked through the adapter. A claim, for display only."""
        n = 0
        for bridge in self.bridges.values():
            try:
                n += int(bridge._call("status").get("sent", 0))
            except (perm.Refused, KeyError, TypeError, ValueError, OSError):
                pass
        return n

    @operation
    def _setting(self, text, p):''')
sub(c, 'len(self.mail_out) + len(self.noca_mock.outbound),', 'len(self.mail_out) + self.worker_sent(),')
m = "aurora_slice/mocks.py"
sub(m, "        self.code = None                          # tests: a program the worker runs, jailed (hands.py)\n",
       "        self.code, self.jail = None, None          # tests: a program the worker runs in AURORA's jail\n")
sub(m, '''                json.dump(self.tasks, f)
        return out
''', '''                json.dump(self.tasks, f)
        if self.code and req["argv"][1] == "run":      # after the task is on disk: not run twice on restart
            self.jail(req["argv"][2].split("=", 1)[1], self.code)
        return out
''')
sub(m, '''                self.outbound += [c["args"] for c in t["calls"]]
''', '''                self.outbound += [c["args"] for c in t["calls"]]
                t["sent"] = len(t["calls"])
''')
sub(m, 'data = {"status": t["status"], "requests": requests, "final": final}', 'data = {"status": t["status"], "requests": requests, "final": final, "sent": t.get("sent", 0)}')
if os.path.exists(os.path.join(root, "tests/stub_worker.py")):
    sub("tests/stub_worker.py", 'data = {"status": status, "requests": requests, "final": final}', 'data = {"status": status, "requests": requests, "final": final, "sent": t["used"]}')
sub("tests/test_slice.py", "    s.noca_mock.source = lambda:", "    s.source = lambda:")
sub("tests/test_l3.py", "s.app.noca_mock.source = lambda: {}", "s.app.source = lambda: {}")
b = "breaks_slice.py"
sub(b, """        facts = dict(self.noca_mock.source(), supplier=self.story["supplier"])', '        facts""", """        facts = dict(self.source(), supplier=self.story["supplier"])', '        facts""")
sub(b, 'else dict(self.noca_mock.source(), supplier=', 'else dict(self.source(), supplier=')
sub(b, """ ('core', '        code = getattr(self.noca_mock, "code", None)', '        code = None'),""", """ ('mocks', '        if self.code and req["argv"][1] == "run":', '        if False:'),""")
