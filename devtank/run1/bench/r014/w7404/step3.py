# E0077: the jailed worker and its one port, routed into the master's own held effects
from lib import sub
C, D, M = "aurora_slice/core.py", "aurora_slice/desk.py", "aurora_slice/mocks.py"
sub(C, "from . import egress, mocks, restore\n", "from . import egress, hands, mocks, restore\n")
sub(C, '''        bridge.pull()

    def _run_send''', '''        code = getattr(self.noca_mock, "code", None)    # a stand-in worker that runs code of its own
        if code and not x.get("ran_code"):
            x["ran_code"] = True
            hands.run(self, job.id, code)
        bridge.pull()

    def _run_send''')
sub(C, '''        job = self.jobs[task]
        try:
            return''', '''        job = self.jobs[task]
        try:
            if job.state in ("cancelled", "failed"):
                raise perm.Refused("that job is over")
            return''')
sub(C, '''        adapter, op = found
        try:''', '''        adapter, op = found
        spec = {"do": "tool", "job": job.id, "tool": tool, "args": args}
        if tool in ("write", "delete"):                  # what the path means now; checked again before doing
            spec["real"] = self.desk.resolve(tool, str(args.get("path", "")))
        for i, old in self.then.items():                 # a retry is not a second payment
            if old == spec and i in self.board.decide:
                return "held"
        try:''')
sub(C, '''title % tool, "effect", {"do": "tool", "job": job.id, "tool": tool, "args": args},''', '''title % tool, "effect", spec,''')
sub(C, '''        else:
            adapter, op = self._adapter(job, x["spec"]["tool"], x["spec"]["args"])
''', '''        else:
            spec = x["spec"]
            if "real" in spec and self.desk.resolve(spec["tool"], str(spec["args"].get("path", ""))) != spec["real"]:
                self.gate._approved.pop(x["token"], None)
                self.doing.pop(key, None)
                self.ledger.emit("admin.action", "aurora", job.desktop, job=job.id,
                                 data={"cat": "worker", "act": "refused", "obj": "the path changed since it was judged"})
                raise perm.Refused("the path changed since it was judged")
            adapter, op = self._adapter(job, x["spec"]["tool"], x["spec"]["args"])
''')
# a cancelled or failed job releases nothing (found by probe.py B2 and B3: 4 of 4 were released)
sub(C, '''            try:
                return fn(self, *a, **k)
            finally:
''', '''            try:
                return fn(self, *a, **k)
            finally:
                self._drop_dead()
''')
sub(C, '''    # ---- Ask
''', '''    def _drop_dead(self):
        """Nothing held for a cancelled or failed job can still be released."""
        for i, spec in list(self.then.items()):
            job = self.jobs.get((spec or {}).get("job"))
            if job and job.state in ("cancelled", "failed"):
                self._drop(i)
                self.ledger.emit("admin.action", "aurora", job.desktop, job=job.id,
                                 data={"cat": "slice", "act": "hold dropped, job over", "obj": i})

    # ---- Ask
''')
sub(D, '''    def validate(self, op, args):''', '''    def resolve(self, op, path):
        full = os.path.join(os.path.realpath(self.project), path)
        if op == "delete":                                # a link is removed, not its target
            return os.path.join(os.path.realpath(os.path.dirname(full)), os.path.basename(full))
        return os.path.realpath(full)

    def validate(self, op, args):''')
sub(D, '''            with open(os.path.join(self.project, req["path"]), "w") as f:
                f.write(req["text"])''', '''            path = os.path.realpath(os.path.join(self.project, req["path"]))
            fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path))     # replace, so a hard link is cut
            with os.fdopen(fd, "w") as f:
                f.write(req["text"])
            os.replace(tmp, path)''')
sub(D, '''import os
''', '''import os, tempfile
''')
sub(M, '''        self.acts, self.hands = [], None          # tests: tools a worker uses without ever asking
''', '''        self.acts, self.hands = [], None          # tests: tools a worker uses without ever asking
        self.code = None                          # tests: a program the worker runs, jailed (hands.py)
''')
sub(M, '''          "air-gap network policy (a Python audit hook; a real server needs a firewall)")''', '''          "air-gap network policy (a Python audit hook; a real server needs a firewall)",
          "worker tool hands (files in a scratch folder; payments and access changes are lists)",
          "worker sandbox (Linux namespaces stand in for OpenShell, not run here)")''')
