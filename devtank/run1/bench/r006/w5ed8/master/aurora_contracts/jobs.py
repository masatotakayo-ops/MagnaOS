from dataclasses import dataclass, field
from . import need

MOVES = {"new": {"running"}, "running": {"held", "checking", "failed"},
         "held": {"running", "failed"}, "checking": {"done", "running", "failed"},
         "done": set(), "failed": set()}


@dataclass
class Job:
    asked_by: str
    desktop: str
    budget_requests: int
    trust: str = "propose"
    state: str = "new"
    evidence: list = field(default_factory=list)
    trail: list = field(default_factory=list)

    def __post_init__(self):
        need(self.asked_by and self.desktop, "a job names who asked and which desktop")
        need(self.budget_requests > 0, "a job has a budget")
        need(self.trust in ("propose", "review", "report"), "unknown trust level")

    def move(self, to, by):
        need(to in MOVES[self.state], f"no move from {self.state} to {to}")
        if to == "done":
            need(by == "checker", "only the checker marks a job done")
            need(self.evidence, "done needs evidence")
        self.trail.append((self.state, to, by))
        self.state = to
