from .. import need

MAP = {"planner_step": "worker.step", "approval_request": "worker.held"}


def translate(task_event):
    kind = task_event.get("kind")
    if kind == "verdict":
        return "verify.pass" if task_event.get("ok") is True else "verify.fail"
    need(kind in MAP, f"unmapped NOCA event {kind!r}")
    return MAP[kind]
