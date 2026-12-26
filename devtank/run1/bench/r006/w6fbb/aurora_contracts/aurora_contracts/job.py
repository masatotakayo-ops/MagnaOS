"""Job model. The job is the one unit: only the checker marks it done, only with evidence;
a failed check replans and keeps verified steps; every state change is an event."""
from dataclasses import dataclass, field

TRUST = ("propose", "act_with_review", "act_and_report")
MOVES = {"queued": {"running", "cancelled"},
         "running": {"held", "checking", "failed", "cancelled"},
         "held": {"running", "cancelled", "failed"},
         "checking": {"done", "running", "failed"},
         "done": set(), "failed": set(), "cancelled": set()}
EVENT = {("queued", "running"): "work.started", ("running", "held"): "worker.held",
         ("held", "running"): "worker.released", ("checking", "done"): "verify.pass",
         ("checking", "running"): "verify.fail", ("checking", "failed"): "verify.fail"}

class BadMove(Exception):
    pass

@dataclass
class Budget:
    money: float
    requests: int
    spent: float = 0.0
    used: int = 0

    def charge(self, money, requests=1):
        """'ok', 'warn' past 80 percent, or 'stop' (the charge is then not booked)."""
        if money < 0 or requests < 0:
            raise ValueError("negative charge")
        if self.spent + money > self.money or self.used + requests > self.requests:
            return "stop"
        self.spent += money
        self.used += requests
        return "warn" if self.spent > 0.8 * self.money or self.used > 0.8 * self.requests else "ok"

@dataclass
class Job:
    id: str
    asked_by: str
    desktop: str
    project: str
    agents: tuple
    budget: Budget
    stream: object
    trust: str = "propose"
    state: str = "queued"
    steps: list = field(default_factory=list)       # {"what", "verified"}
    evidence: list = field(default_factory=list)
    result: object = None

    def __post_init__(self):
        if not (self.id and self.asked_by and self.desktop) or self.trust not in TRUST:
            raise ValueError("job needs id, asker, desktop and a known trust level")

    def _move(self, to, actor):
        if to not in MOVES[self.state]:
            raise BadMove("%s -> %s" % (self.state, to))
        name = EVENT.get((self.state, to))
        self.state = to
        if name:
            self.stream.emit(name, self.id, self.desktop, actor, {"state": to})

    def start(self, actor): self._move("running", actor)
    def hold(self, actor): self._move("held", actor)
    def release(self, person):
        if person in self.agents:
            raise BadMove("an agent does not release its own hold")
        self._move("running", person)
    def cancel(self, actor): self._move("cancelled", actor)

    def step(self, actor, what):
        if self.state != "running":
            raise BadMove("steps only while running")
        self.steps.append({"what": what, "verified": False})
        self.stream.emit("worker.step", self.id, self.desktop, actor, {"step": len(self.steps)})

    def submit(self, actor, result):
        self._move("checking", actor)
        self.result = result

    def verdict(self, checker, passed, evidence=(), verified=()):
        """checker is an id that is not one of the job's working agents."""
        if checker in self.agents or not checker.startswith("checker:"):
            raise BadMove("only the checker gives a verdict")
        if self.state != "checking":
            raise BadMove("nothing to check")
        for i in verified:
            self.steps[i]["verified"] = True
        if passed:
            if not [e for e in evidence if e]:
                raise BadMove("done needs evidence")
            self.evidence.extend(evidence)
            self._move("done", checker)
        else:
            self.steps = [s for s in self.steps if s["verified"]]
            self.result = None
            self._move("running", checker)

def next_trust(level, clean_jobs, failed_or_reverted, needed=5):
    """Earned autonomy: up one level after a clean record, down one after a failure."""
    i = TRUST.index(level)
    if failed_or_reverted:
        return TRUST[max(i - 1, 0)]
    return TRUST[min(i + 1, len(TRUST) - 1)] if clean_jobs >= needed else level
