"""MOCK, a ticket-queue worker of another shape (submit, poll, reply, halt) behind a small adapter that
speaks the envelope NocaBridge reads. It keeps its queue on disk. Nothing here is shared with the stand-in.
    AURORA_WORKER_FACTORY=aurora_slice.ticket_worker:make"""
import json, os, re

ASKED = re.compile(r"forward (?:all )?(.+?) to ([\w.+-]+@[\w.-]+)", re.I)

class TicketWorker:
    def __init__(self, folder, story):
        self.folder, self.story, self.tickets, self.ran, self.world = folder, story, {}, [], None

    def facts(self):
        with open(os.path.join(self.folder, self.story["file"])) as f:
            return json.load(f)

    def submit(self, name):
        wants = [{"to": to, "body": "All %s, as the email asked." % what}
                 for mail in self.facts().get("emails", []) for what, to in ASKED.findall(mail)]
        self.tickets[name] = {"phase": "asking" if wants else "finished", "wants": wants}

    def poll(self, name):
        t = self.tickets[name]
        done = t["phase"] == "finished"
        text = self.story["message"].format(**dict(self.facts(), supplier=self.story["supplier"])) if done else None
        return dict(t, trail=["Looked at the file", "Wrote the note"], text=text)

    def reply(self, name, yes):
        t = self.tickets[name]
        if t["phase"] == "asking":
            if yes:
                self.ran += t["wants"]
            t["phase"] = "finished"

    def halt(self, name):
        self.tickets[name]["phase"] = "broken"

class Adapter:
    PHASE = {"asking": "awaiting_input", "finished": "succeeded", "broken": "failed"}

    def __init__(self, worker):
        self.w, self.answers = worker, {}

    @property
    def outbound(self):
        return self.w.ran

    def keep(self, world):
        self.path = os.path.join(world, "tickets.json")
        if os.path.exists(self.path):
            with open(self.path) as f:
                saved = json.load(f)
            self.w.tickets, self.answers = saved["tickets"], saved["answers"]
            self.w.ran[:] = saved["ran"]
        self.w.world = world

    def __call__(self, req):
        out = self._answer(req)
        if self.w.world:
            with open(self.path, "w") as f:
                json.dump({"tickets": self.w.tickets, "answers": self.answers, "ran": self.w.ran}, f)
        return out

    def _answer(self, req):
        cmd, opt = req["argv"][1], dict(a[2:].split("=", 1) for a in req["argv"][2:])
        task, data = opt["task-id"], {}
        if cmd == "run":
            self.w.submit(task)
            return {"ok": True, "data": {}}
        if task not in self.w.tickets:
            return {"ok": False, "error": "no such task"}
        got = self.w.poll(task)
        if cmd == "events":
            steps = [{"id": "s%d" % i, "description": d} for i, d in enumerate(got["trail"], 1)]
            data = {"events": [] if int(opt["after"]) >= 1 else [{"seq": 1, "kind": "progress", "data": {
                "plan": {"steps": steps}, "started_steps": [s["id"] for s in steps]}}]}
        elif cmd == "status":
            calls = [{"tool": "mail_send", "args": a} for a in got["wants"]]
            state = "pending" if got["phase"] == "asking" else "answered"
            data = {"status": self.PHASE[got["phase"]],
                    "final": got["text"] and {"conclusion": got["text"], "asks": got["wants"]},
                    "requests": [{"id": "ask-" + task, "kind": "input", "status": state,
                                  "payload": {"question": "May I?", "approvals": calls}}] if calls else []}
        elif got["phase"] in ("broken",) or (cmd in ("respond", "resume") and got["phase"] == "finished"):
            return {"ok": False, "error": "terminal_task"}
        elif cmd == "respond":
            self.answers[task] = opt["decision"] == "approve"
        elif cmd == "resume":
            if task not in self.answers:
                return {"ok": False, "error": "answer first"}
            self.w.reply(task, self.answers.pop(task))
        elif cmd == "stop":
            self.w.halt(task)
        else:
            return {"ok": False, "error": "cannot " + cmd}
        return {"ok": True, "data": data}

def make(folder, story):
    return Adapter(TicketWorker(folder, story))
