"""NOCA (screen workers). Driven through its agent command line. NOCA pauses before tool calls,
not effects, so AURORA answers every held request itself, one permit per request, and the
flag that switches the pause off is refused."""
from .base import BaseAdapter, read, act
from ..permissions import Denied

CLI = "cmd/task.go"
# NOCA task event -> AURORA event. Others (audit, progress internals) go to the Ledger only.
EVENTS = {"created": "worker.started", "progress": "worker.step",
          "request_queued": "worker.held", "response_recorded": "worker.released"}

def translate(noca_events):
    """NOCA can never produce verify.pass: only AURORA's checker marks a job done."""
    return [EVENTS[e["type"]] for e in noca_events if e.get("type") in EVENTS]

class Adapter(BaseAdapter):
    name, version = "noca", "0807956"
    OPS = {
        "status": read("status", (CLI, 'Use:   "status <target>"')),
        "events": read("events", (CLI, 'Use:   "events <target>')),
        "run": act("run", ["run", "input"], ("agent/src/noca_agent/executor.py", "def needs_approval(")),
        "approve": act("respond --decision approve", ["run", "input"], (CLI, 'decision != "approve" && decision != "deny"')),
        "deny": act("respond --decision deny", ["write"], (CLI, 'decision != "approve" && decision != "deny"')),
        "stop": act("stop", ["write"], (CLI, 'Use:   "stop <target>"')),
    }

    def validate(self, op, args, desktop):
        if any("approve-tools" in str(v) or "approve_tools" in str(v) for kv in args.items() for v in kv):
            raise Denied("NOCA's own pause must stay on")
        if op in ("approve", "deny") and not args.get("request_id"):
            raise Denied("a decision names its request")
