"""AURORA desk relay contract: what AURORA may forward to a desktop agent.
Closed enums. Anything not listed is UNKNOWN and refused."""
from enum import Enum

class Kind(Enum):
    READ = "read"; ACT = "act"; STOP = "stop"; REFUSE = "refuse"; UNKNOWN = "unknown"

R, A, S, X = Kind.READ, Kind.ACT, Kind.STOP, Kind.REFUSE
# Every tool each agent exposes (checked against the agent's own code by probe.py).
TOOLS = {
    "skyfall": {"look": R, "screenshot": R, "click": A, "type": A, "press": A,
                "scroll": A, "drag": A, "open": A, "stop": S},
    "freefall": {"freefall_observe": R, "freefall_task_status": R, "freefall_tasks": R,
                 "freefall_act": A, "freefall_stop": S,
                 # the brain picks the steps: the gate would see a goal, not an effect
                 "freefall_run_task": X, "freefall_point": X,
                 # screen goes to the brain's own decider model; mode is the user's choice
                 "freefall_decide": X, "freefall_set_mode": X},
}
# Parsed verbs (freefall/commands.py) that are one visible step.
STEP_VERBS = {"click", "double", "drag", "scroll", "type", "press", "open", "move", "wait",
              "el_press", "el_type", "el_focus"}

def decide(agent, tool, args, parse_line=None, elements=None):
    """(Kind, reason). Only READ, ACT and STOP are forwarded; ACT goes to the gate first."""
    kind = TOOLS.get(agent, {}).get(tool, Kind.UNKNOWN)
    if kind in (Kind.UNKNOWN, Kind.REFUSE):
        return kind, "tool not forwardable"
    if tool == "freefall_act":
        lines = args.get("lines")
        if set(args) != {"lines"} or not isinstance(lines, list) or len(lines) != 1:
            return X, "one line per gate decision"
        line = lines[0]
        if not isinstance(line, str) or len(line.splitlines()) != 1:
            return X, "not one line"
        cmd = parse_line(line, elements=elements)
        verb = getattr(cmd, "verb", None)
        if verb not in STEP_VERBS:
            return Kind.UNKNOWN if verb is None else X, "verb %s is not a step" % verb
    return kind, "forward"
