"""Freefall desktop agent through its MCP tools: one visible step per gate decision (E0023).
run_task, point, decide, and set_mode are deliberately absent: the gate would see a goal, not a step."""
from .. import permissions as perm
from .base import Adapter, Op

STEP_VERBS = ("click", "double", "drag", "scroll", "type", "press", "open", "move", "wait",
              "el_press", "el_type", "el_focus")

class Freefall(Adapter):
    component = "freefall"
    ops = (
        Op("observe", "read", "freefall.freefall_observe", "What is on my screen"),
        Op("tasks", "read", "freefall.freefall_tasks", "What is the desktop agent doing"),
        Op("act", "outside_write", "freefall.freefall_act", "Do this step on my screen", ("lines",)),
        Op("stop", "write", "freefall.freefall_stop", "Stop on my screen"),
    )

    def validate(self, op, args):
        if op.name != "act":
            return
        lines = args["lines"]
        if not isinstance(lines, list) or len(lines) != 1 or not isinstance(lines[0], str):
            raise perm.Refused("one step per gate decision")
        line = lines[0]
        if len(line.splitlines()) != 1 or ";" in line or line.split(" ")[0] not in STEP_VERBS:
            raise perm.Refused("not a single visible step")

    def build(self, op, args):
        return {"mcp_tool": "freefall_" + op.name, "arguments": args}
