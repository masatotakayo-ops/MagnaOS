from . import need

# Worker and verification rows of the event table in the architecture document.
EVENTS = ("worker.started", "worker.step", "worker.held", "worker.released",
          "worker.takeover", "worker.handback", "verify.pass", "verify.fail",
          "worker.done")


def check(event):
    need(event.get("type") in EVENTS, f"unknown event {event.get('type')!r}")
    for key in ("job", "actor", "at"):
        need(event.get(key), f"event lacks {key}")
    return event
