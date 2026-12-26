from .. import need

TOOLS = ("look", "screenshot", "click", "type", "press", "scroll", "drag", "open", "stop")
READS = ("look", "screenshot", "stop")


def classify(tool):
    need(tool in TOOLS, f"unknown tool {tool}")
    return "read" if tool in READS else "write"
