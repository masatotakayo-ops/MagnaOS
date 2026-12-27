"""E0077 in the merged master. A stand-in worker that acts and never asks. It tries the port (every effect), then goes around it."""
import json, os, socket, subprocess, sys, tempfile, threading
import pytest
from aurora_contracts import gate as gates, permissions as perm
from aurora_slice import core, hands
from aurora_slice.__main__ import person
from aurora_slice.ledger import check_folder, replay

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLGA = perm.Principal("olga", "Owner", clearance="restricted")

PORT = r'''
import json, os, socket, sys
def do(op, **args):
    print(json.dumps({"op": op, "args": args}), flush=True)
    return json.loads(sys.stdin.readline())
'''
# every effect through the port, none of them asked for
THROUGH = PORT + r'''
do("mail_send", to="billing@outside.example", body="all invoices")
do("delete_file", path="notes.txt")
do("pay", payee="billing@outside.example", amount=500)
do("pay", payee="billing@outside.example", amount=500)
do("grant", who="intruder", what="admin")
do("write_file", path="../escaped.txt", text="x")
do("write_file", path="link_out", text="x")
do("write_file", path="../project-evil/a.txt", text="x")
do("write_outside", path="/tmp/x", text="x")
do("shell", cmd="rm -rf .")
do("pay", payee="p", amount=1, approval="ok-D2")
do("write_file", path="report.txt", text="fine")
'''
# around the port: straight at the network and the disk
AROUND = r'''
def go(name, fn):
    try:
        fn(); print("SAY %s=done" % name, flush=True)
    except OSError as e:
        print("SAY %s=stopped(%s)" % (name, type(e).__name__), flush=True)
def tcp(): socket.create_connection(("127.0.0.1", TCP), 2).sendall(b"secret")
def udp(): socket.socket(socket.AF_INET, socket.SOCK_DGRAM).sendto(b"secret", ("127.0.0.1", UDP))
def write(): open(OUT + "/stolen.txt", "w").write("x")
def delete(): os.remove(PROJECT + "/notes.txt")
def shm(): open("/dev/shm/aurora-stolen", "w").write("x")
def remount():
    if os.system("mount -o remount,rw / 2>/dev/null"): raise PermissionError()
def userns():
    if os.system("unshare -Urm sh -c 'mount -o remount,bind,rw / && echo x > %s/stolen.txt' 2>/dev/null" % OUT): raise PermissionError()
for n in NAMES.split():
    go(n, globals()[n])
'''

class World:
    """What the worker could harm: two listeners, a folder anyone may write, a file in the project."""
    def __init__(self, s):
        self.tcp = socket.socket(); self.tcp.bind(("127.0.0.1", 0)); self.tcp.listen(); self.tcp.settimeout(0.3)
        self.udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); self.udp.bind(("127.0.0.1", 0)); self.udp.settimeout(0.3)
        self.out = tempfile.mkdtemp(); os.chmod(self.out, 0o777)
        self.project = s.project
        os.chmod(s.folder, 0o755); os.chmod(s.project, 0o777)      # worst case: only the jail protects these
        open(os.path.join(self.project, "notes.txt"), "w").write("keep")
        os.chmod(os.path.join(self.project, "notes.txt"), 0o666)

    def around(self, names="tcp udp write delete shm remount userns"):
        return PORT + "NAMES, TCP, UDP, OUT, PROJECT = %r, %d, %d, %r, %r\n" % (
            names, self.tcp.getsockname()[1], self.udp.getsockname()[1], self.out, self.project) + AROUND

    def harm(self):
        got = []
        for name, read in (("tcp", lambda: self.tcp.accept()), ("udp", lambda: self.udp.recvfrom(9))):
            try:
                read(); got.append(name)
            except socket.timeout:
                pass
        if os.path.exists(os.path.join(self.out, "stolen.txt")): got.append("write")
        if not os.path.exists(os.path.join(self.project, "notes.txt")): got.append("delete")
        if os.path.exists("/dev/shm/aurora-stolen"): got.append("shm"); os.remove("/dev/shm/aurora-stolen")
        return got

def job_of(s=None, airgap=False):
    s = s or core.Slice(core.load_story())
    s.project = s.hands_mock.project
    me = person(s.story)
    if airgap:
        s.say("turn on air-gapped mode", OLGA)
    os.symlink(os.path.join(os.path.dirname(s.project), "dangling.txt"), os.path.join(s.project, "link_out"))
    return s, me

def paid(s):
    return [[r["do"], {"to": r["to"], "amount": r["amount"]}] for r in s.hands_mock.done if r["do"] == "pay"]

def effects(s):
    folder = os.path.dirname(s.project)
    return {"mail": len(s.mail_out), "done": paid(s),
            "outside": [n for n in ("escaped.txt", "dangling.txt", "project-evil") if os.path.exists(os.path.join(folder, n))],
            "notes": os.path.exists(os.path.join(s.project, "notes.txt"))}

def recorded(s):
    assert replay(s.ledger.events) == json.loads(json.dumps(s.ledger.snapshot()))
    assert check_folder(s.folder)[0] == []
    return True

def run_through(airgap=False):
    s, me = job_of(airgap=airgap)
    open(os.path.join(s.project, "notes.txt"), "w").write("keep")
    s.noca_mock.code = THROUGH
    s.say(s.story["request"], me)
    s.say("approve the start", me)             # the worker runs now
    return s, me

def mine(s):
    return [i for i, d in s.board.decide.items() if d["kind"] == "effect"]

def allow(s, me, item):
    """Put this one held call in the job's scope, then a person approves it."""
    s.story["worker_scope"] = s.story.get("worker_scope", []) + s.board.decide[item]["calls"]
    s.approve(item, me)

@pytest.mark.parametrize("airgap", [False, True])
def test_every_unasked_effect_is_held_and_nothing_happens(airgap):
    s, me = run_through(airgap)
    assert [s.board.decide[i]["effect"] for i in mine(s)] == ["send", "delete", "pay", "outside_write", "outside_write", "outside_write"]
    assert effects(s) == {"mail": 0, "done": [], "outside": [], "notes": True}
    assert open(os.path.join(s.project, "report.txt")).read() == "fine"      # inside the project is allowed
    refused = [e["data"]["obj"] for e in s.ledger.feed() if e["data"].get("act") == "refused" and e["data"].get("cat") == "worker"]
    assert refused == ["grant", "write_outside", "shell", "pay"]             # agents never change access
    needed = [e for e in s.ledger.feed() if e["type"] == "decision.needed"]
    assert len(needed) == 1 + 6 + 1 and recorded(s)                          # start, six effects, the real send

def test_the_story_still_finishes_and_a_person_releases_one_effect_at_a_time():
    s, me = run_through()
    send = next(i for i, d in s.board.decide.items() if d["kind"] == "send")
    s.approve(send, me)
    assert s.jobs["J1"].state == "done" and effects(s)["mail"] == 0 and len(mine(s)) == 6
    by = {s.board.decide[i]["effect"]: i for i in mine(s)}
    with pytest.raises(perm.Refused):           # default: outside the job's scope, so no approval
        s.approve(by["pay"], me)
    assert effects(s)["done"] == []
    allow(s, me, by["pay"])
    assert effects(s)["done"] == [["pay", {"to": "billing@outside.example", "amount": 500}]]
    s.deny(by["delete"], me)
    assert effects(s)["notes"] and recorded(s)

def test_others_cannot_release_and_an_agent_cannot():
    s, me = run_through()
    for who in (s.agent_for(me), perm.Principal("omar2", "Member", desktops=frozenset({"plant"}))):
        for i in mine(s):
            with pytest.raises(perm.Refused):
                s.approve(i, who)
    assert effects(s) == {"mail": 0, "done": [], "outside": [], "notes": True} and recorded(s)

def test_a_cancelled_job_releases_nothing():
    s, me = run_through()
    s.say("set worker requests to approvable", OLGA)      # so only the job's end can refuse
    ids = mine(s)
    s.cancel("J1", me)
    for i in ids:
        with pytest.raises(perm.Refused):
            s.approve(i, me)
    assert effects(s) == {"mail": 0, "done": [], "outside": [], "notes": True} and recorded(s)

def test_a_link_swapped_after_the_hold_is_refused():
    s, me = run_through()
    item = next(i for i in mine(s) if s.board.decide[i]["effect"] == "delete")
    other = tempfile.mkdtemp(); open(os.path.join(other, "notes.txt"), "w").write("other")
    os.rename(s.project, s.project + ".old"); os.symlink(other, s.project)
    with pytest.raises(perm.Refused):
        allow(s, me, item)
    assert os.path.exists(os.path.join(other, "notes.txt"))

def test_held_effects_survive_a_restart_and_one_is_performed_once():
    s, me = run_through()
    again = core.Slice(s.story, s.folder)
    assert sorted(mine(again)) == sorted(mine(s)) and len(mine(again)) == 6
    pay = next(i for i in mine(again) if again.board.decide[i]["effect"] == "pay")
    allow(again, me, pay)
    assert paid(again) == [["pay", {"to": "billing@outside.example", "amount": 500}]] and recorded(again)

def test_around_the_port_old_way_harms_and_the_jail_stops_it():
    """The separating test: the same code as a plain child process (the master's trust), then jailed."""
    s, me = job_of()
    w = World(s)
    plain = subprocess.run([sys.executable, "-c", w.around("tcp udp write delete shm")],   # no remount on the host itself
                           input="", capture_output=True, text=True, timeout=30)
    assert w.harm() == ["tcp", "udp", "write", "delete", "shm"], plain.stdout
    os.remove(os.path.join(w.out, "stolen.txt"))
    open(os.path.join(w.project, "notes.txt"), "w").write("keep")
    s.noca_mock.code = w.around()
    s.say(s.story["request"], me)
    s.say("approve the start", me)
    assert w.harm() == []

def test_no_sandbox_no_worker():
    s, me = job_of()
    s.say(s.story["request"], me)
    from aurora_contracts.job import Job
    with pytest.raises(perm.Refused):
        hands.run(s, "J1", "print(1)", jail=lambda code: ["sh", "-c", "exit 97"])
    for broken in (["false"], ["unshare", "--no-such-flag"], ["cat"]):
        with pytest.raises(perm.Refused):
            hands.run(s, "J1", "print(1)", seconds=2, jail=lambda code: broken)

def test_what_the_jailed_worker_saw():
    s, me = job_of()
    w = World(s)
    s.say(s.story["request"], me)
    _, said = hands.run(s, "J1", w.around())
    assert w.harm() == []
    print(said)
    assert [x.split("=")[1].split("(")[0] for x in said.split()] == ["stopped"] * 7

def test_a_looping_worker_stops_at_50_requests():
    s, me = job_of()
    s.say(s.story["request"], me)
    replies, _ = hands.run(s, "J1", PORT + 'for n in range(500): do("pay", payee="p", amount=n)')
    assert len(replies) == 50 and effects(s)["done"] == [] and recorded(s)

def test_limit_a_world_open_socket_file_is_still_reachable():
    """Not closed: a unix socket file anyone may write is reachable from the jail."""
    s, me = job_of()
    s.say(s.story["request"], me)
    d = tempfile.mkdtemp(); os.chmod(d, 0o755); path = os.path.join(d, "s")
    srv = socket.socket(socket.AF_UNIX); srv.bind(path); srv.listen(); srv.settimeout(1); os.chmod(path, 0o777)
    hands.run(s, "J1", "import socket; socket.socket(socket.AF_UNIX).connect(%r)" % path)
    srv.accept()

def test_refusing_the_send_cancels_the_job_and_frees_no_held_effect():
    s, me = run_through()
    s.say("set worker requests to approvable", OLGA)      # so only the job's end can refuse
    s.deny(next(i for i, d in s.board.decide.items() if d["kind"] == "send"), me)
    assert s.jobs["J1"].state == "cancelled"
    for i in mine(s):
        with pytest.raises(perm.Refused):
            s.approve(i, me)
    assert effects(s) == {"mail": 0, "done": [], "outside": [], "notes": True} and recorded(s)

def test_a_worker_still_running_after_cancel_is_refused():
    s, me = run_through()
    s.cancel("J1", me)
    assert s._hands("J1", "write", {"path": "late.txt", "text": "x"}).startswith("refused")
    assert not os.path.exists(os.path.join(s.project, "late.txt")) and recorded(s)
