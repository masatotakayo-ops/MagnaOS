import os, sys
R = sys.argv[1]
def sub(path, old, new, n=1):
    p = os.path.join(R, path); s = open(p).read()
    assert s.count(old) == n, (path, old, s.count(old))
    open(p, "w").write(s.replace(old, new))
C = "aurora_slice/core.py"
sub(C, '''            self._run(i, resumed=True)
        for jid, job''', '''            try:
                self._run(i, resumed=True)
            except ConnectionError:      # Buzz is away: held again with a Decide item, so go on starting
                if i in self.doing:
                    raise
        for jid, job''')
sub(C, '''    def _propose(self, job_id, text):''', '''    def _propose(self, job_id, text, before=None):
        """Hold the send. before: what the group held at the first try, set when Buzz did not answer."""''')
sub(C, '''            self._show(h.item, job, "Send to %s: %s" % (self.channel, text), "send",
                       {"do": "send", "text": text}, body=text)''', '''            title, spec = "Send to %s: %s" % (self.channel, text), {"do": "send", "text": text}
            if before is not None:
                title = "Send to %s (Buzz did not answer, approve again): %s" % (self.channel, text)
                spec["before"] = before
            self._show(h.item, job, title, "send", spec, body=text)''')
p = os.path.join(R, C); s = open(p).read()
a, b = s.index("        seen = adapter.call(agent, \"read_group\""), s.index("    # ---- whether a person may say yes")
s = s[:a] + '''        try:
            seen = adapter.call(agent, "read_group", job.desktop, {"channel": self.channel})
            if x.get("before") is None:
                first = x["spec"].get("before")          # an earlier try may have reached the group
                x["before"] = [e["id"] for e in seen] if first is None else first
                self.ledger.commit("aurora", "before the send")
            sent = any(e["id"] not in x["before"] and e["pubkey"] == agent.id and
                       gates.digest("buzz.post", {"channel": self.channel, "text": e["content"]}) == approved
                       for e in seen)
            if not sent and job.state == "running":
                self._regrant(x)
                adapter.call(agent, "post", job.desktop, args, approval=x["token"], data_class="internal")
            back = self._read_back(job)          # read before the job leaves "running", so it can be held
        except OSError:
            self.gate._approved.pop(x["token"], None)          # an unused yes does not stay usable
            if job.state != "running":
                raise
            del self.doing[key]
            self.ledger.emit("admin.action", "aurora", job.desktop, job=job.id,
                             data={"cat": "buzz", "act": "no answer, send held again", "obj": self.channel})
            self._propose(job.id, args["text"], x.get("before"))   # hold again, with a new Decide item
            raise
        self.gate._approved.pop(x["token"], None)
        if job.state == "running":
            job.submit(job.agents[0], args["text"])
        job.result = args["text"]
        self.verify(job.id, approved, set(x["before"]), back)

''' + s[b:]
open(p, "w").write(s)
sub(C, '''    def verify(self, job_id, approved_digest, before):''', '''    def _read_back(self, job):
        """The group as the checker, never the job's own agent, sees it."""
        checker = perm.Principal("checker", "Member", kind="agent", owner=job.asked_by,
                                 desktops=frozenset({job.desktop}))
        return self.buzz(checker).call(checker, "read_group", job.desktop, {"channel": self.channel})

    def verify(self, job_id, approved_digest, before, seen=None):''')
sub(C, '''        checker = perm.Principal("checker", "Member", kind="agent", owner=job.asked_by,
                                 desktops=frozenset({job.desktop}))
        try:        # evidence that cannot be read is a failed check, never a crash that strands the job (E0073)
            seen = self.buzz(checker).call(checker, "read_group", job.desktop, {"channel": self.channel})
        except OSError:
            seen = []
''', '''        if seen is None:
            try:    # evidence that cannot be read is a failed check, never a crash that strands the job (E0073)
                seen = self._read_back(job)
            except OSError:
                seen = []
''')
sub("aurora_slice/buzz_live.py", '''            return e.code, e.read().decode(errors="replace")
''', '''            return e.code, e.read().decode(errors="replace")
        except (OSError, http.client.HTTPException, ValueError) as e:    # down, cut off, or half a reply
            raise ConnectionError("Buzz did not answer: %s" % e) from e
''')
sub("aurora_slice/buzz_live.py", "import base64, hashlib, json, os, secrets, time,", "import base64, hashlib, http.client, json, os, secrets, time,")
# the stand-in must fail reads too, or it hides the outage
sub("aurora_slice/mocks.py", '''            if self.down and "query" not in req:''', '''            if self.down:''')
# failure table
sub("tools/make_designs.py", '''test_the_group_is_set_up_only_after_one_admin_yes_and_survives_a_restart_while_held"], 700,''', '''test_the_group_is_set_up_only_after_one_admin_yes_and_survives_a_restart_while_held",
   "Buzz is down when a held send is approved > the job is held again with a new Decide item and a Ledger entry, the caller gets 503, and it is sent once after a later yes > test_outage.py::test_buzz_down_holds_the_send_again_and_it_goes_out_once",
   "The relay stores the message but its reply or the read back is lost > held again; the next yes finds the message and does not post it twice > test_outage.py::test_a_lost_reply_never_posts_twice",
   "The slice restarts during the outage with an approved send > it starts, holds the send again, and waits for a yes > test_outage.py::test_a_restart_during_the_outage_starts_and_holds_the_send"], 700,''')
