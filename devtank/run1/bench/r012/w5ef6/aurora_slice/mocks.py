"""MOCKS. Nothing here is a real NOCA desktop, model, or Buzz relay."""
import json

MOCKED = ("NOCA worker and its sealed desktop (MockNoca; no GPU, KVM, or Incus)",
          "language model (the draft is a fixed template over the findings record)",
          "Buzz relay (MockBuzz, in memory, no event signatures)",
          "Keycloak sign-in (Principals are made by hand)",
          "ledger keys (HMAC stands in for Buzz signing keys)")

FINDINGS = {"line": 3, "cause": "zone 5 over profile", "yield_drop": 4.1}
STEPS = ("Read the Line 3 findings", "Write the message")

def writer(message):
    """MOCK model: fills the story's wording from the record the worker read."""
    return lambda f: message.format(**f)

template_model = writer("Line {line} yield fell {yield_drop} points. Cause: oven 2 {cause}.")

class MockNoca:
    """Speaks the JSON envelope NocaBridge reads. It only drafts: it holds no channel to Buzz."""
    def __init__(self, findings=FINDINGS, model=template_model, steps=STEPS, fail=False):
        self.steps = steps
        self.findings, self.model, self.fail, self.tasks, self.calls = findings, model, fail, {}, []

    def __call__(self, req):
        argv = req["argv"]
        cmd = argv[1]
        opt = dict(a[2:].split("=", 1) for a in argv[2:])
        self.calls.append(cmd)
        task = opt["task-id"]
        if cmd == "run":
            self.tasks[task] = "failed" if self.fail else "succeeded"
            return {"ok": True, "data": {}}
        if cmd == "events":
            plan = {"steps": [{"id": "s%d" % i, "description": d} for i, d in enumerate(self.steps, 1)]}
            batch = [] if int(opt["after"]) >= 1 else [
                {"seq": 1, "kind": "progress", "data": {"plan": plan, "started_steps": ["s1", "s2"]}}]
            return {"ok": True, "data": {"events": batch}}
        if cmd == "status":
            status = self.tasks[task]
            final = {"conclusion": self.model(self.findings)} if status == "succeeded" else None
            return {"ok": True, "data": {"status": status, "requests": [], "final": final}}
        return {"ok": False, "error": "mock NOCA has no %s" % cmd}

class MockBuzz:
    def __init__(self):
        self.log, self.down = [], False

    def as_signer(self, pubkey):
        def transport(req):
            if self.down:
                raise ConnectionError("mock Buzz is down")
            if "query" in req:
                channel = req["query"][0]["#h"][0]
                return [e for e in self.log if ["h", channel] in e["tags"]]
            event = json.loads(json.dumps(req))
            event.update(id=len(self.log), pubkey=pubkey)
            self.log.append(event)
            return {"ok": True}
        return transport
