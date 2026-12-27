"""Job model: the one unit of work. State changes are events. Only the checker closes a job."""
from dataclasses import dataclass, field
from . import permissions as perm

STATES = ("queued", "running", "held", "verifying", "replan", "done", "failed", "cancelled")
TRUST = ("Propose", "Act with review", "Act and report")
MOVES = {
    ("queued", "start"): ("running", "worker.started"),
    ("running", "hold"): ("held", "worker.held"),
    ("held", "release"): ("running", "worker.released"),
    ("running", "submit"): ("verifying", "worker.done"),
    ("verifying", "pass"): ("done", "verify.pass"),
    ("verifying", "fail"): ("replan", "verify.fail"),     # named, never silently running again
    ("replan", "retry"): ("running", "worker.released"),
}
for _s in ("queued", "running", "held", "verifying", "replan"):
    MOVES[(_s, "cancel")] = ("cancelled", "job.cancelled")
    MOVES[(_s, "give_up")] = ("failed", "job.failed")

class BadMove(Exception):
    pass

@dataclass
class Step:
    label: str
    verified: bool = False

@dataclass
class Job:
    id: str
    asked_by: str
    desktop: str
    project: str
    agents: tuple
    engines: tuple
    budget_money: float
    budget_requests: int
    ledger: object = field(repr=False, default=None)
    trust: str = "Propose"
    state: str = "queued"
    steps: list = field(default_factory=list)
    evidence: list = field(default_factory=list)
    result: str = ""
    spent_money: float = 0.0
    spent_requests: int = 0
    held_effect: str = ""
    paid: list = field(default_factory=list)
    warn_at: float = 0.8

    def __post_init__(self):
        if not (self.id and self.asked_by and self.desktop and self.project and self.agents):
            raise BadMove("a job records who asked, desktop, project, and agents")
        if self.trust not in TRUST:
            raise BadMove("unknown trust level")
        self._emit("job.created", self.asked_by, {"id": self.id})

    def _emit(self, etype, actor, data):
        self.ledger.emit(etype, actor, self.desktop, job=self.id, data=data)

    def _move(self, verb, actor, data=None):
        if (self.state, verb) not in MOVES:
            raise BadMove("cannot %s a %s job" % (verb, self.state))
        self.state, etype = MOVES[(self.state, verb)]
        if etype:
            self._emit(etype, actor, dict({"id": self.id}, **(data or {})))

    def start(self, agent):
        self._move("start", agent, {"name": agent})

    def step(self, agent, label, total):
        if self.state != "running":
            raise BadMove("steps only while running")
        self.steps.append(Step(label))
        self._emit("worker.step", agent,
                   {"id": self.id, "index": len(self.steps), "total": total, "label": label})

    def hold(self, agent, effect, kind="send"):
        if kind not in perm.EFFECTS:
            raise BadMove("unknown effect")
        self._move("hold", agent, {"effect": effect})
        self.held_effect = kind

    def suspend(self, agent, why):
        """The worker itself stopped (paused or interrupted). Nothing is waiting for approval."""
        self._move("hold", agent, {"effect": why})
        self.held_effect = "pause"

    def unsuspend(self, agent):
        """The worker reports it is running again. Never lifts a hold that waits for a person."""
        if self.held_effect != "pause":
            raise BadMove("this job waits for a person")
        self._move("release", agent)
        self.held_effect = ""

    def release(self, approver, second_person=False):
        if not perm.may_approve(approver, self.asked_by, self.held_effect, self.desktop, second_person):
            raise BadMove("this person may not release it")
        self._move("release", approver.id)

    def retry(self, person):
        """A person starts the plan again after a failed check."""
        if not perm.may_approve(person, self.asked_by, "send", self.desktop):
            raise BadMove("this person may not run it again")
        self._move("retry", person.id)

    def submit(self, agent, result):
        self._move("submit", agent)
        self.result = result

    def check(self, checker, ok, evidence, verified_steps=()):
        """The checker is never one of the job's own agents. Verified steps survive a replan."""
        if not str(checker).strip() or checker in self.engines:
            raise BadMove("a job is checked by a named checker, never by its engine")
        if checker in self.agents:
            raise BadMove("an agent cannot check its own job")
        if ok and not any(str(x).strip() for x in evidence):
            raise BadMove("done needs evidence")
        if self.state != "verifying":
            raise BadMove("nothing to check")
        for i in verified_steps:
            self.steps[i].verified = True
        self.evidence.extend(evidence)
        self._move("pass" if ok else "fail", checker)
        if not ok:
            self.steps = [s for s in self.steps if s.verified]
            self.result = ""

    def cancel(self, who):
        self._move("cancel", who)

    def give_up(self, who):
        self._move("give_up", who)

    def afford(self, cost, desktop=None, requests=1):
        """Ask before the first effect. desktop is (spent by its other jobs, its budget), or None."""
        if not cost >= 0:
            raise BadMove("budget: a cost is zero or more")
        if not self.spent_money + cost <= self.budget_money + 1e-9:
            raise BadMove("job budget: cost %g, left %g" % (cost, self.budget_money - self.spent_money))
        if desktop and not desktop[0] + self.spent_money + cost <= desktop[1] + 1e-9:
            raise BadMove("desktop budget: cost %g, left %g"
                          % (cost, max(desktop[1] - desktop[0] - self.spent_money, 0)))
        if self.spent_requests + requests > self.budget_requests:
            raise BadMove("budget limit reached: requests")

    def spend(self, money=0.0, requests=1, desktop=None, ref=None):
        """Refuse past the job's or the desktop's limit, and warn once at warn_at of either.
        The same ref is paid once, so it is safe to call again after a kill."""
        if ref is None or ref not in self.paid:
            self.afford(money, desktop, requests)
            self.spent_money += money
            self.spent_requests += requests
            if ref is not None:
                self.paid.append(ref)
        used = max(self.spent_money / self.budget_money if self.budget_money else 0,
                   self.spent_requests / self.budget_requests if self.budget_requests else 0,
                   (desktop[0] + self.spent_money) / desktop[1] if desktop and desktop[1] else 0)
        warned = any(e["type"] == "budget.warn" and e["job"] == self.id for e in self.ledger.events)
        if used >= self.warn_at - 1e-9 and not warned:
            self._emit("budget.warn", "aurora", {"id": self.id, "used": used, "cap": 1.0})

def next_trust(level, verified_without_correction, failed_or_reverted, needed=5):
    """Trust rises one step on a verified record and drops one step on a failure."""
    i = TRUST.index(level)
    if failed_or_reverted:
        return TRUST[max(i - 1, 0)]
    if verified_without_correction >= needed:
        return TRUST[min(i + 1, len(TRUST) - 1)]
    return level
