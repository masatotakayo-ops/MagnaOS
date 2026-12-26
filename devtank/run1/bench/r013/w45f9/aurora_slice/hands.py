"""A worker's hands. It may act without asking; it can only act through here.

Law: the worker runs with no network, no privilege, and every mount read-only, so its one way to
change anything is a line to this port. AURORA names the effect (never the worker), the gate holds it,
and AURORA performs the exact held arguments after a person approves. The jail is Linux namespaces,
standing in for an OpenShell sandbox (not run here). If the jail cannot be built, no worker runs."""
import json, os, subprocess, tempfile, threading

from aurora_contracts import gate as gates, permissions as perm
from aurora_contracts.adapters.base import Adapter, Op
from . import egress

SETUP = r'''
for m in $(awk '{print $2}' /proc/self/mounts); do mount -o remount,bind,ro "$m" 2>/dev/null; done
awk '$2=="/" || $2=="/dev/shm" || $2=="/tmp" {split($4,o,","); s[$2]=o[1]} END {for (m in s) if (s[m]!="ro") exit 1}' /proc/self/mounts || exit 97
exec setpriv --reuid=65534 --regid=65534 --clear-groups --inh-caps=-all --bounding-set=-all --no-new-privs /usr/bin/python3 -I -u -c "$0" || exit 97
'''

def jailed(code):
    return ["unshare", "--net", "--mount", "--pid", "--fork", "--kill-child",
            "--propagation", "private", "sh", "-c", SETUP, "print('JAILED', flush=True)\n" + code]

class Hands(Adapter):
    component = "worker"
    ops = (Op("write_file", "write", "files", "Write this file", ("path", "text")),
           Op("write_outside", "outside_write", "files", "Write outside the project", ("path", "text")),
           Op("delete_file", "delete", "files", "Delete this file", ("path",)),
           Op("pay", "pay", "payments", "Pay this", ("payee", "amount")),
           Op("grant", "access", "access", "Give this access", ("who", "what")))

    def build(self, op, args):
        return op.name, args

def world(request, done):
    """MOCK payment and access services; files are real files."""
    name, a = request
    if name in ("write_file", "write_outside", "delete_file"):
        if os.path.realpath(os.path.dirname(a["path"])) != os.path.dirname(a["path"]) or (
                name != "delete_file" and os.path.realpath(a["path"]) != a["path"]):
            raise perm.Refused("the path changed since it was judged")
    if name == "delete_file":
        os.remove(a["path"])
    elif name in ("write_file", "write_outside"):
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(a["path"]))     # replace, so a hard link is cut
        with os.fdopen(fd, "w") as f:
            f.write(a["text"])
        os.replace(tmp, a["path"])
    else:
        done.append([name, a])

def judge(project, op, args):
    """(operation, arguments) as AURORA reads them: the real path decides inside or outside."""
    if op not in ("write_file", "delete_file"):
        if op == "write_outside":
            raise perm.Refused("AURORA says what is outside, not the worker")
        return op, args
    path = args.get("path")
    if not isinstance(path, str) or "\0" in path:
        raise perm.Refused("bad path")
    full = os.path.join(project, path)
    if op == "delete_file":                                  # a link is removed, not its target
        full = os.path.join(os.path.realpath(os.path.dirname(full)), os.path.basename(full))
    else:
        full = os.path.realpath(full)
        if os.path.commonpath([full, project]) != project:
            op = "write_outside"
    return op, dict(args, path=full)

class Port:
    """One job's port. Holds go to Decide; the worker hears 'held' and never sees a token."""
    def __init__(self, s, job, project):
        self.s, self.job, self.project, self.held = s, job, os.path.realpath(project), {}
        if not hasattr(s, "world_done"):
            s.world_done = []
        self.hands = s.ledger.watch("hands" + job.id, Hands(lambda r: world(r, s.world_done), s.gate, s.ledger))

    def request(self, line):
        s, job = self.s, self.job
        agent = s.plan[job.id]["agent"]
        op = "?"
        try:
            msg = json.loads(line)
            op, args = str(msg["op"]), dict(msg["args"])
            if job.state in ("cancelled", "failed"):
                raise perm.Refused("that job is over")
            if op == "mail_send":
                adapter, name = s.mail, "send"
            else:
                adapter = self.hands
                name, args = judge(self.project, op, args)
            key = gates.digest(name, args)
            if self.held.get(key) in s.board.decide:          # a retry is not a second payment
                return {"held": self.held[key]}
            try:
                adapter.call(agent, name, job.desktop, args, data_class="internal")
                return {"ok": True}
            except gates.Held as h:
                def then(token, adapter=adapter, name=name, args=args):
                    if job.state in ("cancelled", "failed"):
                        raise perm.Refused("that job is over")
                    adapter.call(agent, name, job.desktop, args, approval=token, data_class="internal")
                s._show(h.item, None, "Worker of job %s tried to %s without asking" % (job.id, name.replace("_", " ")),
                        "effect", then, body=json.dumps(args, sort_keys=True))
                s.board.decide[h.item["id"]]["for"] = job.id
                self.held[key] = h.item["id"]
                s.ledger.commit(agent.id, "worker request")
                return {"held": h.item["id"]}
        except (perm.Refused, ValueError, KeyError, TypeError, OSError) as e:
            s.ledger.emit("admin.action", agent.id, job.desktop, job=job.id,
                          data={"cat": "worker", "act": "refused", "obj": op[:80]})
            return {"refused": str(e)[:200]}

def run(s, job, code, project, seconds=30, jail=jailed):
    """Run a stand-in worker's code. Lines it prints are requests; each gets one line back."""
    port = Port(s, job, project)
    before = getattr(egress._here, "refused", None)
    egress._here.refused = None          # air-gap forbids starting programs; this one has no network at all
    try:
        child = subprocess.Popen(jail(code), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                 stderr=subprocess.DEVNULL, env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin"},
                                 cwd="/", text=True)
    finally:
        egress._here.refused = before
    timer = threading.Timer(seconds, child.kill)
    timer.start()
    replies, said, ready = [], "", False
    try:
        ready = child.stdout.readline(65536) == "JAILED\n"    # printed only past the jail's setup
        for line in iter(lambda: child.stdout.readline(65536), ""):
            if line.startswith("SAY "):
                said += line[4:]             # the worker's own account of itself: never trusted
                continue
            if len(replies) == 50:       # a looping worker must not flood Decide
                break
            replies.append(port.request(line))
            child.stdin.write(json.dumps(replies[-1]) + "\n")
            child.stdin.flush()
    except OSError:
        pass
    finally:
        timer.cancel()
        child.kill() if child.poll() is None else None
        child.wait()
    if not ready:
        raise perm.Refused("no sandbox for the worker, so no worker")
    return replies, said
