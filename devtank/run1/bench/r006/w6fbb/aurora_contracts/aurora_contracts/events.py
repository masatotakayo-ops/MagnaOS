"""Event contract (architecture.md, 'The event contract'): every engine event has one sound
and one visual, in every theme. The envelope is hash-chained and signed for the Ledger."""
import hashlib, json

TABLE = {  # name: (sound, visual)
    "worker.started": ("begin", "ripple+world"), "worker.step": ("step", "tick"),
    "worker.held": ("held", "amber"), "worker.released": ("release", "ripple"),
    "worker.takeover": ("takeover", "vignette"), "worker.handback": ("handback", "vignette-light"),
    "worker.done": ("done", "ripple+world"), "verify.pass": ("verify", "sweep+world"),
    "verify.fail": ("fail", "red-edge"), "record.start": ("recStart", "rec-line"),
    "record.stop": ("recStop", "rec-line"), "record.step": ("chip", "dot"),
    "record.blocked": ("warn", "amber"), "workflow.created": ("install", "ripple"),
    "workflow.scheduled": ("flip", "clock-flip"), "workflow.run": ("release", "ripple+world"),
    "workspace.switch": ("whoosh", "colour-wash"), "decision.needed": ("decision", "bell"),
    "decision.done": ("approve-or-deny", "ripple"), "work.started": ("install", "ripple+world"),
    "budget.warn": ("warn", "amber-banner"), "policy.block": ("fail", "red-banner"),
    "meeting.join": ("begin", "meeting-bar"), "meeting.end": ("done", "meeting-bar"),
    "message.post": ("tap", "unread-count"),
}
FIELDS = ("seq", "name", "job", "desktop", "actor", "data", "prev")
STEP_GAP_MS = 110

def present(name, quiet=False, reduced_motion=False, ms_since_step=None):
    sound, visual = TABLE[name]     # an unknown event raises
    if quiet and name != "decision.needed":
        sound = None
    if name == "worker.step" and ms_since_step is not None and ms_since_step < STEP_GAP_MS:
        sound = None
    return sound, ("fade" if reduced_motion else visual)

def _hash(e):
    return hashlib.sha256(json.dumps({k: e[k] for k in FIELDS}, sort_keys=True).encode()).hexdigest()

class Stream:
    def __init__(self, sign, verify):
        """sign(actor, hex)->signature and verify(actor, hex, signature)->bool (Buzz keys)."""
        self.sign, self.verify, self.events = sign, verify, []

    def emit(self, name, job, desktop, actor, data=None):
        if name not in TABLE:
            raise ValueError("unknown event " + name)
        if not (job and desktop and actor):
            raise ValueError("event needs job, desktop and actor")
        e = {"seq": len(self.events) + 1, "name": name, "job": job, "desktop": desktop, "actor": actor,
             "data": dict(data or {}), "prev": self.events[-1]["hash"] if self.events else ""}
        e["hash"] = _hash(e)
        e["sig"] = self.sign(actor, e["hash"])
        self.events.append(e)
        return e

    def check(self, events=None):
        prev = ""
        for i, e in enumerate(self.events if events is None else events, 1):
            if e["seq"] != i or e["prev"] != prev or e["hash"] != _hash(e) or not self.verify(e["actor"], e["hash"], e["sig"]):
                return False
            prev = e["hash"]
        return True
