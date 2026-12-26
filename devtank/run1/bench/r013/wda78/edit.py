"""python3 -I edit.py <slice root> : applies the Replan change (E0067 master). Each anchor must match once."""
import os, sys
ROOT = sys.argv[1]
def sub(path, old, new):
    p = os.path.join(ROOT, path); s = open(p).read()
    assert s.count(old) == 1, (path, old, s.count(old))
    open(p, "w").write(s.replace(old, new))

J = "aurora_contracts/job.py"
sub(J, '"verifying", "done", "failed", "cancelled")', '"verifying", "replan", "done", "failed", "cancelled")')
sub(J, '("verifying", "fail"): ("running", "verify.fail"),',
       '("verifying", "fail"): ("replan", "verify.fail"),\n    ("replan", "start"): ("running", "worker.started"),')
sub(J, 'for _s in ("queued", "running", "held", "verifying"):', 'for _s in ("queued", "running", "held", "verifying", "replan"):')

C = "aurora_slice/core.py"
sub(C, 'self.plan[job.id] = {"agent": self.agent_for(p), "bridge": bridge, "text": text}',
       'self.plan[job.id] = {"agent": self.agent_for(p), "bridge": bridge, "text": text, "person": p}')
sub(C, '''        seen = self.buzz(checker).call(checker, "read_group", job.desktop, {"channel": self.channel})
''', '''        try:        # evidence that cannot be read is a failed check, never a crash that strands the job
            seen = self.buzz(checker).call(checker, "read_group", job.desktop, {"channel": self.channel})
        except OSError:
            seen = None
''')
sub(C, '''        new = [e for e in seen if e["id"] not in before and e["pubkey"] == agent.id]
''', '''        new = [e for e in seen or () if e["id"] not in before and e["pubkey"] == agent.id]
''')
sub(C, '''        facts = dict(self.noca_mock.source(), supplier=self.story["supplier"])
        said = bool(new) and all(re.search(r"(?<![\\w.])%s(?!\\w|\\.\\d)" % re.escape(str(facts[k])), new[0]["content"])
                                 for k in self.story["facts"])
''', '''        try:
            facts = dict(self.noca_mock.source(), supplier=self.story["supplier"])
            wanted = [str(facts[k]).strip() for k in self.story["facts"]]
        except (OSError, ValueError, KeyError, TypeError):
            wanted = []
        said = bool(new and wanted) and all(wanted) and all(       # no facts to compare is not a pass
            re.search(r"(?<![\\w.])%s(?!\\w|\\.\\d)" % re.escape(w), new[0]["content"]) for w in wanted)
''')
sub(C, '''        job.check("checker", ok, found, verified_steps=range(len(job.steps)) if ok else ())
        return ok
''', '''        job.check("checker", ok, found, verified_steps=range(len(job.steps)) if ok else ())
        if not ok:
            self._replan(job_id, "unknown" if seen is None else sum(e["pubkey"] == agent.id for e in seen))
        return ok

    def _replan(self, job_id, sent):
        """The job waits in 'replan' until a person asks for another run. Nothing is sent again by itself."""
        job, plan = self.jobs[job_id], self.plan[job_id]
        p = plan["person"]
        args = {"task_id": job.id, "query": plan["text"], "mode": "sequential"}
        try:
            self.noca.call(p, "run", job.desktop, args)
        except gates.Held as h:
            def again(approval):
                plan["bridge"] = DraftBridge(self.noca, job, p, "yield-analyst")
                try:
                    self.noca.call(p, "run", job.desktop, args, approval=approval)
                except Exception:
                    self._replan(job_id, sent)        # offer it again; the job is still in replan
                    raise
                job.start("yield-analyst")
                job.spend()
                plan["bridge"].pull()
                self._after_worker(job)
            self._show(h.item, job, "Replan, the check failed (group messages from this job: %s). Run the worker again: %s"
                       % (sent, plan["text"]), "replan", again, body="\\n".join(self.board.evidence[job_id]))
''')

B = "aurora_slice/bridge.js"
sub(B, ''' function show(e){ if(e.type!=='job.created') return;''', ''' /* the mockup has no Replan status or column: add both to its own tables */
 STATUS.replan=['Replan','b']; TCOLS.splice(TCOLS.length-1,0,['replan','Replan']);
 function show(e){ if(e.type!=='job.created') return;''')
sub(B, '''  if(e.type==='worker.released') paint('running');''', '''  if(e.type==='worker.released'||e.type==='worker.started') paint('running');
  if(e.type==='verify.fail') paint('replan');''')

sub("tests/test_job.py", 'assert j.state == "running" and [s.label for s in j.steps] == ["good"] and j.result == ""',
    'assert j.state == "replan" and [s.label for s in j.steps] == ["good"] and j.result == ""')
sub("tests/test_slice.py", '''    assert s.jobs["J1"].state == "running" and [e["type"] for e in s.ledger.feed()][-1] == "verify.fail"''',
    '''    assert s.jobs["J1"].state == "replan" and "verify.fail" in [e["type"] for e in s.ledger.feed()]''')
sub("tests/test_slice_carried.py", '''    assert s.jobs["J1"].state == "running" and s.ledger.feed()[-1]["type"] == "verify.fail"''',
    '''    assert s.jobs["J1"].state == "replan" and "verify.fail" in [e["type"] for e in s.ledger.feed()]''')
sub("tools/l1probe.py", '"verify.fail": "running",', '"verify.fail": "replan",')
sub("tools/l1probe.py", '''j2.submit("nora", "r2"); j2.check''', '''j2.start("nora"); j2.submit("nora", "r2"); j2.check''')
sub("tests/test_slice_carried.py", '''        s.say(words, me)
    assert s.jobs["J1"].state == "running"''', '''        s.say(words, me)
    assert s.jobs["J1"].state == "replan"''')
