"""Ask -> job -> worker (NOCA adapter) -> Decide -> checker -> Ledger. The worker, checker, keys,
and sign-in are MOCKS; the job model, event contract, gate, adapter, and bridge are the G2 contracts."""
import hashlib

from aurora_contracts import events, job as jobs, permissions as perm
from aurora_contracts.adapters.noca import Noca, NocaBridge
from aurora_contracts.gate import Gate

MOCKS = ["NOCA desktop worker (no KVM, no model): MockWorker", "model: fixed plan and fixed draft",
         "checker: compares the mock outbox with what was approved", "ledger keys: HMAC, not Buzz keys",
         "sign-in: one fixed Owner, not Keycloak", "NOCA 'run' is not called (the gate holds it; open decision)"]
MAIL = {"to": "orders@solderco.example", "subject": "Line 3 paste shipment",
        "body": "Line 3 needs the delayed solder paste shipment by Friday. Please confirm the date."}


class MockWorker:
    """Answers the adapter's command lines like NOCA. The mail leaves only on resume after approve."""
    STEPS = [{"id": "a", "description": "Read the open purchase order"},
             {"id": "b", "description": "Draft the message to the supplier"},
             {"id": "c", "description": "Send the message"}]

    def __init__(self):
        self.outbox, self.argv, self.log, self.status = [], [], [], "awaiting_input"
        self.request = {"id": "request-send-1", "kind": "input", "status": "pending", "payload": {
            "question": "Send email to supplier", "approvals": [{"tool": "mail_send", "args": MAIL}]}}
        self.answer = None
        self._progress(["a", "b"])

    def _progress(self, started):
        self.log.append({"seq": len(self.log) + 1, "kind": "progress",
                         "data": {"plan": {"steps": self.STEPS}, "started_steps": started}})

    def __call__(self, req):
        op = req["argv"][1]
        arg = dict(a[2:].split("=", 1) for a in req["argv"][2:])
        self.argv.append(req["argv"])
        data = {}
        if op == "events":
            data = {"events": [e for e in self.log if e["seq"] > int(arg["after"])][:100]}
        elif op == "status":
            data = {"status": self.status, "requests": [dict(self.request)],
                    "final": {"conclusion": "Message sent to the supplier"} if self.status == "succeeded" else None}
        elif op == "respond":
            self.answer, self.request["status"] = arg["decision"], "answered"
        elif op == "resume":
            if self.answer == "approve":
                self.outbox.append(dict(MAIL))
                self._progress(["c"])
                self.status = "succeeded"
            else:
                self.status = "stopped"
        return {"ok": True, "data": data}


class Slice:
    def __init__(self):
        self.ledger = events.Ledger(*events.hmac_keys(b"slice-mock"))
        self.gate = Gate()
        self.owner = perm.Principal("olga", "Owner", clearance="restricted")
        self.n, self.bridge, self.worker, self.text = 0, None, None, ""

    def ask(self, text):
        if not str(text).strip():
            raise perm.Refused("ask for something")
        if self.bridge and self.bridge.job.state not in ("done", "failed", "cancelled"):
            raise perm.Refused("one job at a time in this slice")
        self.n, self.text, self.worker = self.n + 1, str(text).strip(), MockWorker()
        j = jobs.Job("WO-S%d" % self.n, self.owner.id, "plant", "line3", ("nora",), ("noca",), 1.0, 10,
                     ledger=self.ledger)
        self.bridge = NocaBridge(Noca(self.worker, self.gate, self.ledger), j, self.owner, "nora")
        self.bridge.pull()
        return j.id

    def decide(self, item_id, decision):
        if self.bridge is None:
            raise perm.Refused("nothing to decide")
        self.bridge.decide(item_id, self.owner, decision=decision)
        j = self.bridge.job
        if j.state == "verifying":
            self._check(j)

    def _check(self, j):
        ok = self.worker.outbox == [MAIL]
        proof = "outbox sha256 " + hashlib.sha256(repr(self.worker.outbox).encode()).hexdigest()
        j.check("checker", ok, [proof] if ok else [], verified_steps=range(len(j.steps)) if ok else ())
        if ok:
            self.ledger.emit("worker.done", "checker", j.desktop, job=j.id, data={"id": j.id})

    def state(self, after=-1):
        j = self.bridge.job if self.bridge else None
        return {"mocked": MOCKS, "text": self.text,
                "job": j and {"id": j.id, "state": j.state, "evidence": j.evidence},
                "open": list(self.bridge.open) if self.bridge else [],
                "sent": len(self.worker.outbox) if self.worker else 0,
                "chain_ok": self.ledger.check(),
                "events": [e for e in self.ledger.events if e["seq"] > after]}
