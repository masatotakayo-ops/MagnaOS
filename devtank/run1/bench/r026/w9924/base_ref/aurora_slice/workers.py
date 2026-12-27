"""The one adapter between the slice and a worker. core.py touches a worker only through Port.

A worker is a factory make(folder, story) -> callable(request) -> envelope (tests/worker_rules.py).
Everything else is optional: keep(world) to outlive AURORA's process, a hands callback for tools it
uses unasked, code it wants run jailed, and outbound, the effects it carried out itself (mocks).
AURORA_WORKER_FACTORY=module:name picks another one; no file of the slice changes."""
import importlib, os

STAND_IN = "aurora_slice.mocks:MockNoca"

class Port:
    def __init__(self, folder, story):
        module, name = os.environ.get("AURORA_WORKER_FACTORY", STAND_IN).split(":")
        self.worker = getattr(importlib.import_module(module), name)(folder, story)

    def __call__(self, req):
        return self.worker(req)

    def keep(self, world):
        getattr(self.worker, "keep", lambda _: None)(world)

    def bind(self, hands):
        self.worker.hands = hands

    def code(self):
        return getattr(self.worker, "code", None)

    def sent(self):
        return len(getattr(self.worker, "outbound", ()))

    def label(self, stand_in_label):
        """What the signed record calls the worker: never the stand-in's name for another one."""
        kind = type(self.worker)
        if kind.__name__ == "MockNoca":
            return stand_in_label
        return "worker (%s.%s, a mock)" % (kind.__module__, kind.__name__)
