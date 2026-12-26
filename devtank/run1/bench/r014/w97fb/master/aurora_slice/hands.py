"""The jailed worker and its one port (E0077), feeding the engine's own tool path.

Law: the worker runs with no network, no privilege, and every mount read-only, so its one way to
change anything is a line to this port. AURORA names the effect from the resolved path and the tool,
the gate holds it, and AURORA performs the held arguments after a person approves. The jail is Linux
namespaces (needs root), standing in for an OpenShell sandbox (not run here). No jail, no worker."""
import json, os, subprocess, threading
from aurora_contracts import permissions as perm
from . import egress

LIMIT = 50          # requests per run: a looping worker must not flood Decide
SETUP = r'''
for m in $(awk '{print $2}' /proc/self/mounts); do mount -o remount,bind,ro "$m" 2>/dev/null; done
awk '$2=="/" || $2=="/dev/shm" || $2=="/tmp" {split($4,o,","); s[$2]=o[1]} END {for (m in s) if (s[m]!="ro") exit 1}' /proc/self/mounts || exit 97
exec setpriv --reuid=65534 --regid=65534 --clear-groups --inh-caps=-all --bounding-set=-all --no-new-privs /usr/bin/python3 -I -u -c "$0" || exit 97
'''

def jailed(code):
    return ["unshare", "--net", "--mount", "--pid", "--fork", "--kill-child",
            "--propagation", "private", "sh", "-c", SETUP, "print('JAILED', flush=True)\n" + code]

def judge(project, tool, args):
    """(tool, args) as AURORA reads them: a path inside the project is written relative to it."""
    if tool == "mail_send":
        return "send", args
    if tool not in ("write", "delete", "pay", "grant"):
        raise perm.Refused("no such tool")       # "send" and "write_outside" are AURORA's words
    if tool not in ("write", "delete"):
        return tool, args
    path = args.get("path")
    if not isinstance(path, str) or not path or "\0" in path:
        raise perm.Refused("bad path")
    root = os.path.realpath(project)
    full = os.path.join(root, path)
    if tool == "delete":                         # a link is removed, not its target
        full = os.path.join(os.path.realpath(os.path.dirname(full)), os.path.basename(full))
    else:
        full = os.path.realpath(full)
    inside = os.path.commonpath([root, full]) == root
    return tool, dict(args, path=os.path.relpath(full, root) if inside else full)

def answer(s, job_id, line):
    """One request line from the worker, one reply."""
    job = s.jobs[job_id]
    try:
        msg = json.loads(line)
        tool, args = str(msg["op"]), dict(msg["args"])
        if job.state in ("cancelled", "failed"):
            raise perm.Refused("that job is over")
        tool, args = judge(s.hands_mock.project, tool, args)
    except (perm.Refused, ValueError, KeyError, TypeError, OSError) as e:
        s.ledger.emit("admin.action", s.agent_of(job).id, job.desktop, job=job.id,
                      data={"cat": "worker", "act": "refused", "obj": str(line)[:80]})
        return "refused: %s" % str(e)[:200]
    return s._hands(job_id, tool, args)

def run(s, job_id, code, seconds=30, jail=jailed):
    """Run a stand-in worker's code. Lines it prints are requests; each gets one line back."""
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
        ready = child.stdout.readline(65536) == "JAILED\n"      # printed only past the jail's setup
        for line in iter(lambda: child.stdout.readline(65536), "") if ready else ():
            if line.startswith("SAY "):
                said += line[4:]             # the worker's own account of itself: never trusted
                continue
            if len(replies) == LIMIT:
                break
            replies.append(answer(s, job_id, line))
            child.stdin.write(json.dumps(replies[-1]) + "\n")
            child.stdin.flush()
    except OSError:
        pass
    finally:
        timer.cancel()
        if child.poll() is None:
            child.kill()
        child.wait()
    if not ready:
        raise perm.Refused("no sandbox for the worker, so no worker")
    return replies, said
