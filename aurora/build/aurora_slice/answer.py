"""Ask that is not a command: a job whose one step is a question to the model service.

The law this file keeps:
1. A sentence that starts with a command word is executed or refused. It never reaches the model.
2. The model's words are data. No line here feeds an answer back to say(), approve(), or any adapter.
3. No engine lock is held over the model call: begin (locked), ask (unlocked), end (locked).
4. "answered" is written only from the model service's own report: done is true and the text is not empty.
5. A job cut off by a restart fails. It is never sent to the worker, and never asked again on a guess."""
import hashlib, re
from aurora_contracts import permissions as perm
from aurora_contracts.job import Job
from .core import ENDED, operation
from .ledger import encode

KIND, LIMIT = "answer", 4000
COMMAND = re.compile(r"^(?:please\W+)?(?:approve|deny|refuse|reject|do not|don'?t|turn|switch|set|worker requests|run it again"
                     r"|chase|show|status|undo|cancel|stop|yes|no|ok|okay|send|start|pay|delete|grant)\b", re.I)

def question(text):
    """True only for a sentence no command path owns."""
    if not isinstance(text, str):
        return False
    t = " ".join(text.split()).lstrip(" .,:;!?\"'()-")
    return bool(t) and not COMMAND.match(t)

@operation
def begin(app, text, p, desktop, model):
    """The job exists, is paid for, and is running before the model hears a word."""
    perm.signed_in(p)
    if p.kind != "person":
        raise perm.Refused("only a person speaks here")
    if len(text) > LIMIT:
        raise perm.Refused("that is longer than %d characters" % LIMIT)
    perm.check(p, "write", desktop, data_class="internal", target_class="internal")     # a Viewer makes no job
    jid = "J%d" % (len(app.jobs) + 1)
    app.plan[jid] = {"kind": KIND, "asker": encode(p), "desktop": desktop, "text": text, "model": model.name}
    app.ledger.commit(p.id, "asked")
    job = app._new_job(jid, app.plan[jid])
    app.jobs[jid] = app.ledger.watch("job" + jid, job)
    try:
        app._must_afford(job)
        app.gate.pass_through(p, "model.ask", {"job": jid, "sha256": digest(text)}, "read", desktop,
                              data_class="internal", target_class="internal")
    except perm.Refused:
        job.give_up("aurora")
        raise
    job.start(job.agents[0])
    cost, others = app._money(job)
    job.spend(cost, desktop=others, ref=jid)
    note(app, job, p.id, "asked", model.name)
    return job

@operation
def end(app, job, reply, error=None):
    """Write what the model service reported. Returns the answer, or raises with the reason."""
    if job.state != "running":
        note(app, job, "aurora", "answer dropped, the job is " + job.state, app.plan[job.id]["model"])
        raise perm.Refused("that job is %s now; the answer was not kept" % job.state)
    text = reply.get("response") if isinstance(reply, dict) else None
    if error or not (isinstance(text, str) and text.strip() and reply.get("done") is True):
        why = str(error or "the model service did not report a finished answer")[:200]
        note(app, job, "aurora", "failed: " + why, app.plan[job.id]["model"])
        job.give_up("aurora")
        raise ConnectionError("%s: %s" % (job.id, why))
    said = str(reply.get("model") or "")
    note(app, job, "aurora", "answered", said)
    job.submit(job.agents[0], text)
    job.check("checker", True, ["model %s reported done" % said,
                                "answer sha256 %s, %d characters" % (digest(text)[:12], len(text)),
                                "the content was not fact-checked"])
    return text

def ask(app, lock, anchor, text, p, desktop, model):
    """The three phases. anchor() runs after each locked phase, before anyone is told."""
    with lock:
        try:
            job = begin(app, text, p, desktop, model)
        finally:
            anchor()
    reply, error = None, None
    try:
        reply = model.reply(p, desktop, text)
    except (OSError, ValueError, KeyError, perm.Refused) as e:
        error = "%s: %s" % (type(e).__name__, e)
    with lock:
        try:
            return job, end(app, job, reply, error)
        finally:
            anchor()

def interrupted(app, job):
    """Called by recover() for an answer job that had not ended."""
    note(app, job, "aurora", "failed: interrupted by a restart", app.plan[job.id]["model"])
    job.give_up("aurora")

def note(app, job, actor, act, obj):
    app.ledger.emit("admin.action", actor, job.desktop, job=job.id, data={"cat": "model", "act": act, "obj": obj})

def digest(text):
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()

def shown(app):
    """What Work shows for each answer job."""
    return {j: {"text": p["text"], "state": app.jobs[j].state, "answer": app.jobs[j].result}
            for j, p in app.plan.items() if p.get("kind") == KIND and j in app.jobs}
