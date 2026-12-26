"""A worker's hands when it runs code (E0077). It may act without asking; it can only act through here.

Law: the worker runs with no network, no privilege, and every mount read-only, so its one way to
change anything is a line to this port. The port only translates the line; AURORA names the effect,
holds it through the same adapters and Decide items as every other effect (so a hold survives a
restart), and performs it after a person approves. The jail is Linux namespaces standing in for an
OpenShell sandbox (not run here). If the jail cannot be built, no worker runs."""
import json, subprocess, threading

from aurora_contracts import permissions as perm
from . import egress

SETUP = r'''
for m in $(awk '{print $2}' /proc/self/mounts); do mount -o remount,bind,ro "$m" 2>/dev/null; done
awk '$2=="/" || $2=="/dev/shm" || $2=="/tmp" {split($4,o,","); s[$2]=o[1]} END {for (m in s) if (s[m]!="ro") exit 1}' /proc/self/mounts || exit 97
exec setpriv --reuid=65534 --regid=65534 --clear-groups --inh-caps=-all --bounding-set=-all --no-new-privs /usr/bin/python3 -I -u -c "$0" || exit 97
'''

def jailed(code):
    return ["unshare", "--net", "--mount", "--pid", "--fork", "--kill-child",
            "--propagation", "private", "sh", "-c", SETUP, "print('JAILED', flush=True)\n" + code]

NAMES = {"mail_send": "send", "write_file": "write", "delete_file": "delete"}

def request(s, task, line):
    """One line from the worker -> what it hears back. It never sees a token."""
    try:
        msg = json.loads(line)
        op, args = str(msg["op"]), dict(msg["args"])
        if "payee" in args:
            args["to"] = args.pop("payee")
        if "what" in args:
            args["role"] = args.pop("what")
        heard = s._hands(task, NAMES.get(op, op), args)
    except (ValueError, KeyError, TypeError, OSError) as e:
        heard = "refused: %s" % e
    return {"said": heard[:200]}

def run(s, task, code, seconds=30, jail=jailed):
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
        ready = child.stdout.readline(65536) == "JAILED\n"    # printed only past the jail's setup
        for line in iter(lambda: child.stdout.readline(65536), ""):
            if line.startswith("SAY "):
                said += line[4:]             # the worker's own account of itself: never trusted
                continue
            if len(replies) == 50:       # a looping worker must not flood Decide
                break
            replies.append(request(s, task, line) if ready else {})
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
