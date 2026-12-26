import re
M = "master/"
def sub(f, old, new, count=1):
    s = open(M + f).read()
    assert s.count(old) >= 1, (f, old[:80])
    open(M + f, "w").write(s.replace(old, new, count))
CONF = re.compile(r"^<<<<<<<[^\n]*\n(.*?)^=======\n(.*?)^>>>>>>>[^\n]*\n", re.S | re.M)
def resolve(f, choose):
    s = open(M + f).read()
    it = iter(choose)
    s = CONF.sub(lambda m: next(it)(m[1], m[2]), s)
    open(M + f, "w").write(s)
ours = lambda a, b: a
theirs = lambda a, b: b
# core: one send path: E0107 keeps "before" with the job, E0106 signs the hold, E0109 reads back before submit
send = '''        x["before"] = x.get("before") if x.get("before") is not None else self.plan[job.id].get("before")
        try:
            seen = adapter.call(agent, "read_group", job.desktop, {"channel": self.channel})
            if x["before"] is None:
                # kept with the job, not the yes: a send that landed but was not answered is not sent twice
                x["before"] = self.plan[job.id]["before"] = [e["id"] for e in seen]
                self.ledger.commit("aurora", "before the send")
            sent = any(e["id"] not in x["before"] and e["pubkey"] == agent.id and
                       gates.digest("buzz.post", {"channel": self.channel, "text": e["content"]}) == approved
                       for e in seen)
            if not sent and job.state == "running":
                self._regrant(x)
                adapter.call(agent, "post", job.desktop, args, approval=x["token"], data_class="internal")
            try:                             # read before the job leaves "running", so it can be held
                back = self._read_back(job)
            except OSError:
                adapter.call(agent, "read_group", job.desktop, {"channel": self.channel})   # away: raises
                try:
                    back = self._read_back(job)
                except OSError:
                    back = []        # Buzz answers, the checker still cannot read: a failed check (E0073)
        except OSError as why:       # refused, hung, or the relay is not there
            held = job.state == "running"
            self._hold_send_again(job, key, x, args)
            if not held:
                raise
            raise ConnectionError("Buzz could not be reached; the send is held again: %s" % why) from why
'''
resolve("aurora_slice/core.py", [lambda a, b: send])
sub("aurora_slice/core.py", '''        del self.doing[key]
        if job.state == "running":
            self._propose(job.id, args["text"])          # a new Decide item
''', '''        del self.doing[key]
        if job.state == "running":
            self.ledger.emit("admin.action", "aurora", job.desktop, job=job.id,
                             data={"cat": "buzz", "act": "unreachable, held again", "obj": self.channel})
            self._propose(job.id, args["text"])          # a new Decide item
            for d in self.board.decide.values():
                if d["job"] == job.id and d["kind"] == "send":
                    d["note"] = "Buzz could not be reached. Nothing is lost. Approve to try again."
''')
s = open(M + "aurora_slice/core.py").read()
s = s.replace('self.verify(job.id, approved, set(x["before"]))\n        self.plan[job.id].pop("before", None)',
              'self.verify(job.id, approved, set(x["before"]), back)')
s = s.replace('self.verify(job.id, approved, set(x["before"]))\n', 'self.verify(job.id, approved, set(x["before"]), back)\n')
a = s.index("    def verify(self, job_id"); b = s.index('        new = [e for e in seen', a)
s = s[:a] + '''    def _read_back(self, job):
        """The group as the checker, never the job's own agent, sees it."""
        checker = perm.Principal("checker", "Member", kind="agent", owner=job.asked_by,
                                 desktops=frozenset({job.desktop}))
        return self.buzz(checker).call(checker, "read_group", job.desktop, {"channel": self.channel})

    def verify(self, job_id, approved_digest, before, seen=None):
        """Read the group back. Pass only if one new message of this agent is exactly what was approved
        and says what the source file says. The checker reads the file itself, not the worker's copy."""
        job = self.jobs[job_id]
        agent = self.agent_of(job)
        if seen is None:
            try:    # evidence that cannot be read is a failed check, never a crash that strands the job (E0073)
                seen = self._read_back(job)
            except OSError:
                seen = []
''' + s[b:]
# restore: a send held again during start-up must not stop the start
assert "except ConnectionError:      # already held again" in s
open(M + "aurora_slice/core.py", "w").write(s)

resolve("deploy/compose.yaml", [theirs])
resolve("deploy/smoke.sh", [lambda a, b: "  for f in gate_check.py refusal_check.py up_check.py live_check.py meeting_check.py; do\n"])

def rows(a, b):
    out = [l.rstrip() for l in a.split("\n") if l.strip()]
    head = out[0]
    buzz_down = b.split("\n")[0]
    last = out[-1].replace("], 700,", ",")
    return "\n".join([buzz_down, out[0], last]) + '''
   "Buzz is down when a held send is approved > the job is held again with a new Decide item and a Ledger entry, the caller gets 503, and it is sent once after a later yes > test_outage.py::test_buzz_down_holds_the_send_again_and_it_goes_out_once",
   "The relay stores the message but its reply or the read back is lost > held again; the next yes finds the message and does not post it twice > test_outage.py::test_a_lost_reply_never_posts_twice",
   "The slice restarts during the outage with an approved send > it starts, holds the send again, and waits for a yes > test_outage.py::test_a_restart_during_the_outage_starts_and_holds_the_send"], 700,
'''
resolve("tools/make_designs.py", [rows, theirs])

# slice_service: refusals at the door of a desktop that is open here, recorded before the 403
f = "deploy/staging/slice_service.py"
s = open(M + f).read()
a = s.index('            if desktop not in apps or act not in'); b = s.index('        def do_GET', a)
s = s[:a] + '''            if desktop not in boards.apps or act not in ("approve", "deny"):
                return
            scheme, _, tok = self.headers.get("Authorization", "").partition(" ")
            try:
                p = identity.authenticate(tok if scheme == "Bearer" else "", keys,
                                          keycloak.ISSUER, keycloak.AUDIENCE, time.time())
            except perm.Refused:
                return                                  # no name to sign for
            try:
                desktops.resolve(p, desktop, known=tuple(boards.apps))
            except perm.Refused as why:
                app, lock = boards.get(desktop)
                with lock:
                    app.refused_try(act, a.get("id", "unnamed"), p, why)

''' + s[b:]
s = s.replace("got[0] not in apps:", "got[0] not in boards.apps:")
s = s.replace('''            with locks[got[0]]:
                self._json(200, {"recorded": meeting.joined(apps[got[0]].ledger, *got)})''', '''            app, lock = boards.get(got[0])
            with lock:
                self._json(200, {"recorded": meeting.joined(app.ledger, *got)})''')
open(M + f, "w").write(s)
