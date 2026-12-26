"""NOCA is driven by its own command line. It pauses before tool calls, not effects (E0008)."""
import re
from .. import permissions as perm
from .base import Adapter, Op

class Noca(Adapter):
    component = "noca"
    ops = (
        # A run can do anything on screen, so it is held as an access-level effect before it starts.
        Op("run", "outside_write", "noca.commands", "Have a worker do this", ("task_id", "query", "mode")),
        Op("status", "read", "noca.commands", "How is that worker doing", ("task_id",)),
        Op("events", "read", "noca.commands", "Show the worker steps", ("task_id", "after")),
        Op("pause", "write", "noca.commands", "Pause the worker", ("task_id",)),
        Op("stop", "write", "noca.commands", "Stop the worker", ("task_id",)),
        Op("respond", "outside_write", "noca.respond", "Approve the worker step", ("task_id", "request_id", "decision")),
    )

    def validate(self, op, args):
        for k in ("task_id", "request_id"):
            if k in args and not re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]*$", str(args[k])):
                raise perm.Refused("bad %s" % k)
        if op.name == "run" and (args["mode"] not in ("sequential", "parallel") or not args["query"].strip()):
            raise perm.Refused("mode is sequential or parallel, and the query is not empty")
        if op.name == "respond" and args["decision"] not in ("approve", "deny"):
            raise perm.Refused("decision is approve or deny")

    def build(self, op, args):
        # --approve-tools is never passed: that would authorize every tool for the run.
        argv = ["noca-agent", op.name]
        for k in op.params:
            argv.append("--%s=%s" % (k.replace("_", "-"), args[k]))
        return {"argv": argv}
