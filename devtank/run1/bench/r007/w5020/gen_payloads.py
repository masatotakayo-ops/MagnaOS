# Writes aurora_contracts/data/payloads.json. Field "x?" is optional; a list means alternative shapes.
import json, sys
S, I, N, B, L = "str", "int", "num", "bool", "strs"
ID = {"id": S}; NAMED = {"id": S, "name": S}
P = {
 "worker.started": [NAMED], "worker.step": [{"id": S, "index": I, "total": I, "label": S}],
 "worker.held": [{"id": S, "effect": S}], "worker.released": [ID], "worker.takeover": [ID],
 "worker.handback": [ID], "worker.done": [ID], "worker.click": [ID],
 "verify.pass": [{"id": S, "name?": S}], "verify.fail": [ID],
 "record.start": [{"at": I}], "record.step": [{"label": S, "index?": I}], "record.blocked": [{"reason": S, "label?": S}],
 "record.stop": [{"steps": I, "seconds?": N, "discarded?": B}], "record.discard": [{"steps": I}], "record.mic": [{"on": B}],
 "workflow.created": [{"id": S, "name": S, "steps?": L}], "workflow.scheduled": [{"id": S, "when": "str|null", "next?": "str|null"}],
 "workflow.run": [{"id": S, "name?": S}],
 "workspace.switch": [{"name": S, "from?": S, "index?": I}], "workspace.mode": [{"mode": S, "src?": S}],
 "decision.needed": [{"id?": S, "source": S}, {"title": S, "body": S, "source": S}],
 "decision.done": [{"id": S, "outcome": S}, {"name": S, "by": S}],
 "work.started": [{"id": S, "name?": S}],
 "budget.warn": [{"id": S, "used": N, "cap": N}], "policy.block": [{"id": S, "rule": S}],
 "meeting.join": [{"id": S, "name": S, "plat": S}], "meeting.end": [NAMED], "meeting.notetaker": [ID],
 "huddle.start": [{"where": S, "hid": S, "ppl": L, "ags": L, "src": S}], "huddle.end": [{"hid": S, "src?": S}],
 "message.post": [{"group": S}], "group.created": [{"name": S}], "reaction.add": [{}],
 "inbox.reply": [{"id": S, "to": S}], "calendar.book": [NAMED], "artifact.created": [{"id": S, "name": S, "type": S}],
 "setting.changed": [{"key": S, "value": "json", "from?": "json", "src?": S}],
 "setup.done": [{"path": S, "workspace": S, "airgap": B, "values": "obj", "done": L, "skipped": L, "written": I}],
 "company.renamed": [{"from": S, "to": S, "src?": S}], "airgap.on": [{"src": S}], "airgap.off": [{"src": S}],
 "engine.connected": [NAMED], "store.installed": [NAMED], "window.resize": [{"id": S, "w": I, "h": I}],
 "job.created": [{"id": S}], "job.cancelled": [ID], "job.failed": [ID],
 "admin.action": [{"component": S, "op": S}, {"cat": S, "act": S, "obj": S, "src?": S}],
}
open(sys.argv[1], "w").write(json.dumps(P, indent=1, sort_keys=True) + "\n")
print(len(P), "events")
