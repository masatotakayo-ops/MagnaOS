"""Permission model and the one safety gate. Deny by default.
Law: a read needs a role; an effect needs a role AND a one-use permit from the gate, bound to
(actor, desktop, component, operation, argument digest)."""
import hashlib, itertools, json
from dataclasses import dataclass, field

ROLES = {"guest": 0, "viewer": 1, "member": 2, "admin": 3, "owner": 4}
CLASSES = ("public", "internal", "confidential", "restricted")
# Effects that always hold unless a written rule says otherwise (architecture, safety gate).
ALWAYS_HOLD = frozenset({"send", "delete", "pay", "access", "credential", "write_outside"})
EFFECTS = ALWAYS_HOLD | {"write", "run", "input"}
QUESTIONS = ("right_target", "spend_send_or_access", "injected_instruction",
             "previous_step_ok", "single_clear_target")

class Denied(Exception):
    pass

@dataclass(frozen=True)
class Actor:
    id: str
    kind: str                       # "person" or "agent"
    roles: dict                     # desktop -> role; "*" means the whole workspace
    clearance: str = "internal"
    owner: "Actor | None" = None    # required for agents

def role_on(actor, desktop):
    best = max((ROLES[actor.roles[d]] for d in (desktop, "*") if d in actor.roles), default=None)
    if actor.kind == "agent":       # an agent never holds more than its owner does
        if actor.owner is None or actor.owner.kind != "person":
            return None
        cap = role_on(actor.owner, desktop)
        best = None if best is None or cap is None else min(best, cap)
    return best

def cleared(actor, classification):
    level = CLASSES.index(actor.clearance)
    if actor.kind == "agent":
        level = -1 if actor.owner is None else min(level, CLASSES.index(actor.owner.clearance))
    return CLASSES.index(classification) <= level

def derived_class(sources):
    """An artifact takes the highest classification of anything it was made from."""
    return max(sources, key=CLASSES.index, default="internal")

def can(actor, desktop, minimum, classification="internal"):
    have = role_on(actor, desktop)
    return have is not None and have >= ROLES[minimum] and cleared(actor, classification)

def digest(args):
    return hashlib.sha256(json.dumps(args, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

@dataclass(frozen=True)
class Request:
    actor: Actor
    desktop: str
    component: str
    op: str
    args_digest: str
    effects: frozenset

@dataclass
class Ticket:
    id: str
    request: Request
    verdict: str                    # "allow", "hold" or "block"
    reasons: tuple
    spent: bool = False
    approved_by: str = ""

class Gate:
    def __init__(self, allow_rules=()):
        """allow_rules: (component, op) pairs an admin has written to let through without a hold."""
        self.allow_rules = set(allow_rules)
        self._tickets, self._ids = {}, itertools.count(1)
        self.log = []

    def check(self, actor, desktop, component, op, args, effects, answers, hints=()):
        """answers: the five questions, True meaning 'safe'. A missing answer is unsafe.
        hints: verdicts from screeners (Hover, NeMo). A hint can only make the result stricter."""
        effects = frozenset(effects)
        reasons = []
        if not effects or effects - EFFECTS:
            reasons.append("undeclared effect")
        if not can(actor, desktop, "member"):
            reasons.append("actor lacks member role")
        if answers.get("injected_instruction") is not True:
            reasons.append("instruction in input")
        verdict = "block" if reasons else "allow"
        if verdict == "allow":
            unsafe = [q for q in QUESTIONS if answers.get(q) is not True]
            if unsafe:
                verdict, reasons = "hold", ["unanswered or unsafe: " + ", ".join(unsafe)]
            if effects & ALWAYS_HOLD and (component, op) not in self.allow_rules:
                verdict, reasons = "hold", reasons + ["effect always holds"]
        order = ("allow", "hold", "block")
        for h in hints:
            h = h if h in order else "hold"
            if order.index(h) > order.index(verdict):
                verdict, reasons = h, reasons + ["screener"]
        t = Ticket("t%d" % next(self._ids),
                   Request(actor, desktop, component, op, digest(args), effects), verdict, tuple(reasons))
        self._tickets[t.id] = t
        self.log.append((t.id, actor.id, component, op, verdict))
        return t

    def approve(self, ticket, approver):
        t = self._tickets.get(ticket.id)
        if t is not ticket or t.verdict != "hold":
            raise Denied("only a held ticket can be approved")
        if approver.kind != "person":
            raise Denied("only a person approves")
        if not can(approver, t.request.desktop, "member"):
            raise Denied("approver lacks member role on this desktop")
        t.verdict, t.approved_by = "allow", approver.id
        self.log.append((t.id, approver.id, t.request.component, t.request.op, "approved"))

    def redeem(self, ticket, actor, desktop, component, op, args):
        t = self._tickets.get(getattr(ticket, "id", None))
        if t is None or t is not ticket:
            raise Denied("no permit from this gate")
        if t.verdict != "allow" or t.spent:
            raise Denied("permit not usable: %s%s" % (t.verdict, " (spent)" if t.spent else ""))
        r = t.request
        if (r.actor.id, r.desktop, r.component, r.op, r.args_digest) != (actor.id, desktop, component, op, digest(args)):
            raise Denied("permit was issued for a different action")
        t.spent = True
