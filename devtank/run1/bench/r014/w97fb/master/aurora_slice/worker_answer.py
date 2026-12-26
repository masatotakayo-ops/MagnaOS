"""How a person may answer a worker's own action request: one workspace setting, three values (E0078).
The owner's default is in-scope: approval only for calls inside the job's scope. A job's scope is an
exact list of calls (tool and every argument), empty unless the story names some.
Only "approve" is governed. Refusing is always open to a person who may decide."""
import json, re
from aurora_contracts import permissions as perm
from aurora_contracts.adapters.noca import Noca

KEY = "aur.worker_answer"
_WORDS = re.compile(r"(?:set )?worker requests (?:to |are )?(approvable|refuse[- ]only|in[- ]scope(?: only)?)$", re.I)

def phrase(text):
    """The value a typed sentence asks for, or None."""
    m = _WORDS.match(text)
    return m and m[1].lower().replace(" only", "" if "scope" in m[1].lower() else " only").replace(" ", "-")

def _plain(call):
    return json.dumps([call.get("tool"), call.get("args")], sort_keys=True)

def why_not(mode, calls, scope):
    """None if a person may approve this request, else the reason. calls is what was shown (None if
    AURORA never saw the request)."""
    if mode == "approvable":
        return None
    if mode == "in-scope":
        allowed = {_plain(c) for c in scope}
        if calls and all(_plain(c) in allowed for c in calls):
            return None
        return "that is outside this job's scope; it can only be refused"
    return "a worker's own request can only be refused"

class PolicedNoca(Noca):
    """The same rule where the yes is used, so a token made at the gate cannot go round Decide."""
    def __init__(self, transport, gate, ledger, rule):
        super().__init__(transport, gate, ledger)
        self._rule = rule               # (person, task_id, request_id, op) -> reason or None

    def call(self, p, op_name, desktop, args=None, approval=None, **checks):
        a = dict(args or {})
        if approval is not None and (op_name == "respond" and a.get("decision") == "approve" or op_name == "answer"):
            why = self._rule(p, a.get("task_id"), a.get("request_id"), op_name)
            if why:
                self.gate._approved.pop(approval, None)          # the yes does not stay usable
                self.ledger.emit("admin.action", p.id, desktop, job=a.get("task_id"),
                                 data={"cat": "noca", "act": "approve.refused", "obj": str(a.get("request_id"))})
                raise perm.Refused(why)
        return super().call(p, op_name, desktop, args, approval=approval, **checks)
