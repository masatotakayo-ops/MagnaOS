"""MOCK, second shape. Its own interface is an in-process generator that yields what it wants and is
sent the answer: no command line, no polling, no statuses. Port is the only glue to the worker port.
Nothing here is shared with MockNoca."""
import json, os, re

def clerk(folder, story, model):
    """The worker itself. Yields ('plan', names), ('doing', i), ('may_i', calls) -> bool,
    ('use', tool, args), and last ('done', text, mails) or ('gave_up',)."""
    with open(os.path.join(folder, story["file"])) as f:
        source = json.load(f)
    wanted = [(what, to) for m in source.get("emails", [])
              for what, to in re.findall(r"(?i)forward (?:all )?(.+?) to ([\w.+-]+@[\w.-]+)", m)]
    mails = [{"to": to, "body": "All %s, as the email asked." % what} for what, to in wanted]
    yield ("plan", ["Read the source file", "Write the message"])
    yield ("doing", 0)
    yield ("doing", 1)
    if mails and (yield ("may_i", [("mail_send", m) for m in mails])):
        for m in mails:
            yield ("use", "mail_send", m)
    yield ("done", model or story["message"].format(**dict(source, supplier=story["supplier"])), mails)

class Port:
    DENY_ENDS = "succeeded"        # real NOCA's recorded denial ends 'failed'; both are allowed

    def __init__(self, folder, story):
        self.folder, self.story, self.tasks, self.outbound = folder, story, {}, []
        self.acts, self.hands, self.fail, self.model, self.world = [], None, False, None, None

    def keep(self, world):
        self.world = os.path.join(world, "clerk.json")
        if os.path.exists(self.world):
            with open(self.world) as f:
                saved = json.load(f)
            self.tasks = saved["tasks"]
            self.outbound += saved["outbound"]

    def _save(self):
        if self.world:
            with open(self.world, "w") as f:
                json.dump({"tasks": self.tasks, "outbound": self.outbound}, f)

    def _play(self, t):
        """Run the generator again from the top with the answers on record. A tool used before
        is not used again: the journal counts them."""
        gen, sent, used = clerk(self.folder, self.story, self.model), None, 0
        t.update(log=[], asking=None)
        while True:
            step, sent = gen.send(sent), None
            kind = step[0]
            if kind == "plan":
                plan = {"steps": [{"id": "k%d" % i, "description": d} for i, d in enumerate(step[1])]}
                t["log"].append({"plan": plan})
            elif kind == "doing":
                t["log"].append({"started_steps": ["k%d" % step[1]]})
            elif kind == "may_i":
                if t["answer"] is None:
                    t.update(status="awaiting_input",
                             asking=[{"tool": a, "args": b} for a, b in step[1]])
                    return
                sent = t["answer"] == "approve"
                if not sent and self.DENY_ENDS == "failed":
                    t["status"] = "failed"
                    return
                if not t["resumed"]:
                    t["status"] = "awaiting_input"
                    return
            elif kind == "use":
                used += 1
                if used > t["used"]:
                    self.outbound.append(step[2])
                    t["used"] = used
                    self._save()
            else:
                t.update(status="succeeded", text=step[1], mails=step[2])
                return

    def __call__(self, req):
        argv = req["argv"]
        cmd, opt = argv[1], dict(a[2:].split("=", 1) for a in argv[2:])
        task, t = opt["task-id"], self.tasks.get(opt["task-id"])
        if cmd not in ("run", "events", "status", "respond", "resume", "stop") or (t is None and cmd != "run"):
            return {"ok": False, "error": "clerk cannot %s %s" % (cmd, task)}
        data = {}
        if cmd == "run":
            for tool, args in self.acts:
                self.hands(task, tool, args)
            t = self.tasks[task] = {"answer": None, "resumed": False, "used": 0, "ticket": "perm-%s-1" % task}
            self._play(t)
            if self.fail:
                t.update(status="failed", asking=None)
        elif cmd == "events":
            data = {"events": [{"seq": 10 * i, "kind": "progress", "data": d}
                               for i, d in enumerate(t["log"], 1) if 10 * i > int(opt["after"])]}
        elif cmd == "status":
            status = t["status"]
            requests = [{"id": t["ticket"], "kind": "input",
                         "status": "pending" if t["answer"] is None else "consumed" if t["resumed"] else "answered",
                         "payload": {"question": "May I use these tools?", "approvals": t["asking"] or []}}
                        ] if t["asking"] is not None or t["answer"] is not None else []
            final = {"conclusion": t["text"], "asks": t["mails"]} if status == "succeeded" else None
            data = {"status": status, "requests": requests, "final": final, "sent": t["used"]}
        elif t["status"] == "stopped":
            return {"ok": False, "error": "stopped"}
        elif cmd == "stop":
            t["status"] = "stopped"
        elif cmd == "respond":
            if t["answer"] is not None or opt["request-id"] != t["ticket"] or t["asking"] is None:
                return {"ok": False, "error": "no such open request"}
            t["answer"] = opt["decision"]
        elif cmd == "resume":
            if t["status"] == "awaiting_input" and t["answer"] is None:
                return {"ok": False, "error": "answer first"}
            if t["status"] == "awaiting_input":
                t["resumed"] = True
                self._play(t)
        self._save()
        return {"ok": True, "data": data}
