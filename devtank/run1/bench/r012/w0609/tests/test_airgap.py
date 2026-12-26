import os, socket, subprocess, sys, urllib.request, ctypes
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import airgap
from aurora_slice.core import Slice

LENA = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))
BOSS = perm.Principal("omar", "Owner")
ASK = "Send the Line 3 findings to Plant leads"
OUT = "192.0.2.1"                      # TEST-NET-1: never a real host
BASE = ["job.created", "decision.needed", "decision.done", "admin.action:run", "worker.started",
        "worker.step", "worker.step", "worker.held", "decision.needed", "decision.done",
        "worker.released", "admin.action:post", "verify.pass"]

@pytest.fixture(autouse=True)
def one_workspace():
    """The hook is per process: a test must not inherit another test's switched-on workspace."""
    airgap._guards.clear()

def stream(s):
    return [e["type"] + (":" + e["data"]["act"] if e["type"] == "admin.action" else "") for e in s.ledger.events]

def story(on, label="internal", cloud=False, attach=True):
    s = Slice()
    if attach:
        g = airgap.attach(s, label)
        if cloud:
            g.settings.set("desk.plant.cloud", BOSS, "cloud", "plant")
        if on:
            g.set(BOSS, True)
    n = len(s.ledger.events)
    job = s.ask(ASK, LENA)
    while s.decide:
        s.approve(next(iter(s.decide)), LENA)
    assert job.state == "done" and len(s.buzz_mock.log) == 1 and s.ledger.check(s.ledger.head())
    return s, n

def test_off_is_the_story_as_before():
    base, _ = story(False, attach=False)
    s, n = story(False)
    assert n == 0 and stream(base) == BASE and stream(s) == BASE
    assert [e["data"] for e in s.ledger.events] == [e["data"] for e in base.ledger.events]
    assert s.buzz_mock.log == base.buzz_mock.log

def test_on_the_story_completes_with_local_mocks_only():
    s, n = story(True)
    assert stream(s) == ["setting.changed", "airgap.on"] + BASE
    assert (s.airgap.local_calls, s.airgap.cloud_calls) == (1, 0)

def test_open_work_on_a_cloud_desktop_goes_to_the_cloud_only_when_off():
    off, n = story(False, "open", cloud=True)
    assert (off.airgap.local_calls, off.airgap.cloud_calls) == (0, 1) and stream(off)[n:] == BASE
    on, n = story(True, "open", cloud=True)
    assert (on.airgap.local_calls, on.airgap.cloud_calls) == (1, 0)
    assert stream(on)[n:] == BASE[:4] + ["admin.action:refused"] + BASE[4:]

def test_internal_work_never_goes_to_the_cloud():
    s, _ = story(False, "internal", cloud=True)
    assert (s.airgap.local_calls, s.airgap.cloud_calls) == (1, 0)

def udp():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as k:
        k.sendto(b"x", (OUT, 9))

def tcp():
    with socket.socket() as k:
        k.settimeout(0.2)
        k.connect((OUT, 9))

WAYS = {"udp": (udp, OUT), "tcp": (tcp, OUT),
        "dns": (lambda: socket.getaddrinfo("api.example.invalid", 443), "api.example.invalid"),
        "url": (lambda: urllib.request.urlopen("http://api.example.invalid/x", timeout=0.2), "api.example.invalid"),
        "spawn": (lambda: os.spawnv(os.P_WAIT, "/bin/true", ["true"]), "os."),
        "subprocess": (lambda: subprocess.run(["true"]), "subprocess.Popen"),
        "system": (lambda: os.system("true"), "os.system"),
        "ctypes": (lambda: ctypes.CDLL(None), "ctypes.dlopen")}

@pytest.mark.parametrize("name", sorted(WAYS))
def test_each_way_out_is_refused_and_recorded_while_on(name):
    way, target = WAYS[name]
    s = Slice()
    airgap.attach(s).set(BOSS, True)
    before = len(s.ledger.events)
    with pytest.raises(perm.Refused):
        way()
    new = s.ledger.events[before:]
    assert len(new) == 1 and new[0]["data"]["act"] == "refused" and new[0]["data"]["obj"].startswith(target)
    assert s.ledger.check(s.ledger.head())

def test_a_local_proxy_does_not_carry_a_url_outside(monkeypatch):
    with socket.socket() as proxy:
        proxy.bind(("127.0.0.1", 0)); proxy.listen(); proxy.settimeout(0.3)
        url = "http://127.0.0.1:%d" % proxy.getsockname()[1]
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": url}))
        s = Slice()
        airgap.attach(s).set(BOSS, True)
        with pytest.raises(perm.Refused):
            opener.open("http://api.example.invalid/x", timeout=0.3)
        with pytest.raises(socket.timeout):
            proxy.accept()                       # nothing arrived

def test_this_machine_stays_reachable_and_off_refuses_nothing():
    s = Slice()
    g = airgap.attach(s)
    g.set(BOSS, True)
    with socket.socket() as srv:
        srv.bind(("127.0.0.1", 0)); srv.listen()
        socket.create_connection(("localhost", srv.getsockname()[1]), timeout=1).close()
    g.set(BOSS, False)
    n = len(s.ledger.events)
    assert subprocess.run(["true"]).returncode == 0 and len(s.ledger.events) == n

def test_only_an_admin_switches_it():
    s = Slice()
    g = airgap.attach(s)
    with pytest.raises(perm.Refused):
        g.set(LENA, True)
    assert not g.on() and not s.ledger.events
