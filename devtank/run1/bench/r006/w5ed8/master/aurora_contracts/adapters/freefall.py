from .. import need

ALLOWED = ("freefall_act", "freefall_observe", "freefall_commands",
           "freefall_task_status", "freefall_tasks", "freefall_stop", "freefall_commit")


def relay(send, tool, line=""):
    """Forward listed tools only, and one visible step at a time."""
    need(tool in ALLOWED, f"tool refused: {tool}")
    need("\n" not in line and "\r" not in line, "one step line only")
    need(line.split(" ")[0] not in ("point", "task"), "verb refused inside act")
    return send(tool, line)
