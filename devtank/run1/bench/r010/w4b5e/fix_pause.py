def sub(f, old, new, n=1):
    t = open(f).read(); assert t.count(old) == n, (f, old, t.count(old)); open(f, "w").write(t.replace(old, new))
j = "master/aurora_contracts/job.py"
sub(j, '''    def release(self, approver):''', '''    def suspend(self, agent, why):
        """The worker itself stopped (paused or interrupted). Nothing is waiting for approval."""
        self._move("hold", agent, {"effect": why})
        self.held_effect = "pause"

    def unsuspend(self, agent):
        """The worker reports it is running again. Never lifts a hold that waits for a person."""
        if self.held_effect != "pause":
            raise BadMove("this job waits for a person")
        self._move("release", agent)
        self.held_effect = ""

    def release(self, approver):''')
n = "master/aurora_contracts/adapters/noca.py"
sub(n, '''        status, job = state["status"], self.job
        if job.state not in ("queued", "running", "held"):
            return
''', '''        status, job = state["status"], self.job
        if job.state not in ("queued", "running", "held"):
            return
        if status in ("paused", "interrupted") and not self.open:
            if job.state == "queued":
                job.start(self.agent)
            if job.state == "running":
                job.suspend(self.agent, "the worker is %s" % status)
            return
        if job.state == "held" and job.held_effect == "pause" and status in ("planning", "running", "pausing", "succeeded"):
            job.unsuspend(self.agent)
''')
sub(n, '''            self.job.hold(self.agent, payload["question"], kind=item["effect"])
''', '''            self.job.hold(self.agent, payload["question"], kind=item["effect"])
        elif self.job.state == "held" and self.job.held_effect == "pause":
            self.job.held_effect = item["effect"]      # now a person must decide
''')
sub(n, '''    def _verdict(self, state):''', '''    def resume(self, approver):
        """A person continues a paused or interrupted worker."""
        if self.job.state != "held" or self.job.held_effect != "pause" or self.open:
            raise perm.Refused("that worker is not paused")
        self._approved("resume", approver)
        return self.pull()

    def _verdict(self, state):''')
open("master/tests/test_adapters.py", "a").write('''
@pytest.mark.parametrize("status", ["paused", "interrupted"])
def test_noca_paused_or_interrupted_holds_the_job_until_a_person_resumes(ledger, owner, status):
    b, worker = bridge(ledger, owner, _look("running") + _look(status) + [_ok("resume", {})] + _look("running"))
    b.job.start("nora")
    b.pull()
    b.pull()
    assert b.job.state == "held" and b.job.held_effect == "pause"
    bot = perm.Principal("bot", "Member", kind="agent", owner=owner.id, desktops=frozenset({"plant"}))
    viewer = perm.Principal("vi", "Viewer", desktops=frozenset({"plant"}))
    for who_ in (bot, viewer):
        with pytest.raises(perm.Refused):
            b.resume(who_)
    assert worker.sent("resume") == []
    b.resume(owner)
    assert len(worker.sent("resume")) == 1 and b.job.state == "running"

def test_noca_a_request_on_a_paused_worker_still_waits_for_a_person(ledger, owner):
    b, worker = bridge(ledger, owner, _look("paused") + _look("awaiting_input", _req("r1")) + _look("running", _req("r1")))
    b.pull()
    b.pull()
    b.pull()
    assert b.job.state == "held" and b.job.held_effect != "pause"
    with pytest.raises(perm.Refused):
        b.resume(owner)
    assert worker.sent("resume") == []
''')
B = "master/breaks.py"
sub(B, "BREAKS = [\n", '''BREAKS = [
 ('adapters/noca', 'aurora_contracts/adapters/noca.py', 'if status in ("paused", "interrupted") and not self.open:', 'if False:'),
 ('adapters/noca', 'aurora_contracts/adapters/noca.py', 'self.job.held_effect = item["effect"]', 'pass'),
 ('adapters/noca', 'aurora_contracts/adapters/noca.py', 'if self.job.state != "held" or self.job.held_effect != "pause" or self.open:', 'if False:'),
''')
