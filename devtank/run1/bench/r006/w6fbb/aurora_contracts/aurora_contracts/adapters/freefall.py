"""Freefall (desktop agent, MCP). One visible step per permit; the brain never picks steps."""
from .base import BaseAdapter, read, act, refuse
from ..permissions import Denied

M = "src/freefall/mcp/__init__.py"
def tool(n): return (M, "def %s(" % n)
STEP_VERBS = frozenset({"click", "double", "drag", "scroll", "type", "press", "open", "move", "wait",
                        "el_press", "el_type", "el_focus"})

class Adapter(BaseAdapter):
    name, version = "freefall", "a85dec9"
    OPS = {n: op for n, op in (
        ("freefall_observe", read("freefall_observe", tool("freefall_observe"))),
        ("freefall_task_status", read("freefall_task_status", tool("freefall_task_status"))),
        ("freefall_tasks", read("freefall_tasks", tool("freefall_tasks"))),
        ("freefall_act", act("freefall_act", ["input"], tool("freefall_act"))),
        ("freefall_stop", act("freefall_stop", ["write"], tool("freefall_stop"))),
        ("freefall_run_task", refuse("freefall_run_task", tool("freefall_run_task"))),
        ("freefall_point", refuse("freefall_point", tool("freefall_point"))),
        ("freefall_decide", refuse("freefall_decide", tool("freefall_decide"))),
        ("freefall_set_mode", refuse("freefall_set_mode", tool("freefall_set_mode"))))}

    def __init__(self, gate, transport, parse_verb):
        """parse_verb(line) -> verb or None: Freefall's own parser (commands.parse_line)."""
        super().__init__(gate, transport)
        self.parse_verb = parse_verb

    def validate(self, op, args, desktop):
        if op == "freefall_act":
            lines = args.get("lines")
            if set(args) != {"lines"} or not isinstance(lines, list) or len(lines) != 1 \
                    or not isinstance(lines[0], str) or len(lines[0].splitlines()) != 1:
                raise Denied("one line per permit")
            if self.parse_verb(lines[0]) not in STEP_VERBS:
                raise Denied("not one visible step")
