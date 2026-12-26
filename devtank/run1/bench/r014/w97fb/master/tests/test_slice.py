"""The G3 slice: L1, L2, L4, and the four open slots. Each test starts from a fresh Ledger folder."""
import http.client, json, os, shutil, socket, subprocess, sys, tempfile, threading, time
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import core, mocks
from aurora_slice.__main__ import person, run
from aurora_slice.ledger import check_folder, replay
from aurora_slice.server import make

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = lambda name: core.load_story(os.path.join(ROOT, "aurora_slice", "config", name))
OLGA = perm.Principal("olga", "Owner", clearance="restricted")
ORDER = ["job.created", "decision.needed", "decision.done", "worker.started", "worker.step", "worker.step",
         "worker.held", "decision.needed", "decision.done", "worker.released", "worker.done", "verify.pass"]

def kinds(s):
    return [e["type"] for e in s.ledger.feed() if e["type"] not in ("admin.action", "setting.changed")]

def recorded(s):
    """Genome: judge the machine by replaying the Ledger, not by the events a test expects."""
    assert replay(s.ledger.events) == json.loads(json.dumps(s.ledger.snapshot()))
    return True

def start(name="story.json"):
    s = core.Slice(CFG(name))
    return s, person(s.story)

def to_send(name="story.json"):
    s, me = start(name)
    s.say(s.story["request"], me)
    s.say("approve the start", me)
    return s, me

# ---- L1 and L2
@pytest.mark.parametrize("name", ["story.json", "story2.json"])
def test_ask_to_done_by_sentences_only(name):
    s, me = start(name)
    states = []
    for sentence in (s.story["request"], "approve the start", "approve the send"):
        s.say(sentence, me)
        assert recorded(s)
        states.append((s.jobs["J1"].state, len(s.buzz_mock.log), len(s.board.decide)))
    assert states == [("queued", 0, 1), ("held", 0, 1), ("done", 1, 0)]
    assert kinds(s) == ORDER and s.jobs["J1"].evidence
    assert s.story["supplier"] in s.buzz_mock.log[0]["content"]
    assert check_folder(s.folder, state=True)[0] == []

def test_one_command():
    for extra in ([], ["--story", os.path.join(ROOT, "aurora_slice", "config", "story2.json")]):
        p = subprocess.run([sys.executable, "-B", "-m", "aurora_slice", *extra], cwd=ROOT, capture_output=True, text=True)
        assert p.returncode == 0 and "J1 is done" in p.stdout and "VERIFIED" in p.stdout, p.stdout + p.stderr

def test_the_sent_bytes_are_the_approved_bytes():
    s, me = to_send()
    text = list(s.board.decide.values())[0]["body"]
    s.say("approve the send", me)
    assert [e["content"] for e in s.buzz_mock.log] == [text]

def test_checker_reads_the_source_not_the_worker():
    s, me = to_send()
    s.noca_mock.source = lambda: {"item": "solder paste", "line": 3, "days_late": 9, "emails": []}
    s.say("approve the send", me)
    assert s.jobs["J1"].state == "replan" and [e["type"] for e in s.ledger.feed()][-1] == "verify.fail"

def test_group_down_holds_again_and_the_failure_is_recorded():
    s, me = to_send()
    s.buzz_mock.down = True
    with pytest.raises(ConnectionError):
        s.say("approve the send", me)
    assert s.jobs["J1"].state == "held" and len(s.board.decide) == 1 and recorded(s)
    assert any(e["type"] == "admin.action" and e["data"]["act"].endswith(" failed") for e in s.ledger.feed())
    s.buzz_mock.down = False
    s.say("approve the send", me)
    assert s.jobs["J1"].state == "done"

def test_deny_sends_nothing_and_a_cancelled_job_mints_no_token():
    s, me = to_send()
    s.say("deny", me)
    assert s.jobs["J1"].state == "cancelled" and s.buzz_mock.log == [] and recorded(s)
    s, me = to_send()
    item = next(iter(s.board.decide))
    s.jobs["J1"].cancel(me.id)
    with pytest.raises(perm.Refused):
        s.approve(item, me)
    assert s.buzz_mock.log == [] and s.gate._approved == {}
    assert recorded(s)              # the dropped item has no event: only the Ledger's state shows it

@pytest.mark.parametrize("words", ["do not approve", "approve nothing", "I approve of lunch", "approve D9"])
def test_only_the_closed_sentences_decide(words):
    s, me = to_send()
    with pytest.raises(perm.Refused):
        s.say(words, me)
    assert s.jobs["J1"].state == "held" and s.buzz_mock.log == []

def test_who_may_not_approve():
    s, me = to_send()
    for who in (perm.Principal("bob", "Member", desktops=frozenset({"plant"})),
                perm.Principal("vi", "Viewer", desktops=frozenset({"plant"})), s.agent_of(s.jobs["J1"])):
        for verb in (s.approve, s.deny):
            with pytest.raises(perm.Refused):
                verb(next(iter(s.board.decide)), who)
    assert s.jobs["J1"].state == "held" and len(s.board.decide) == 1

def test_any_gate_hold_shows_in_decide():
    s, me = start()
    with pytest.raises(Exception):
        with_hold = core.operation(lambda self: self.mail.call(me, "send", "plant", {"to": "a@b.example", "body": "x"}))
        with_hold(s)
    assert kinds(s) == ["decision.needed"] and len(s.board.decide) == 1 and recorded(s)

# ---- L2: the stored chain
STATE_AFTER = {"worker.started": "running", "worker.held": "held", "worker.released": "running",
               "worker.done": "verifying", "verify.pass": "done"}

def test_a_change_is_on_record_before_its_event():
    s, me = start()
    for words in (s.story["request"], "approve the start", "approve the send"):
        s.say(words, me)
    seen = 0
    for i, e in enumerate(s.ledger.events):
        if e["type"] in STATE_AFTER:
            assert replay(s.ledger.events[:i])["jobJ1.state"] == STATE_AFTER[e["type"]], e["type"]
            seen += 1
    assert seen >= 5

def test_tamper_suite_refuses_all():
    s, me = start()
    run_story = [s.say(x, me) for x in (s.story["request"], "approve the start", "approve the send")]
    d = s.folder
    p = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "tools", "ledger_tamper.py"), d + "/ledger.jsonl",
                        d + "/head.json", "sh tools/vt.sh {ledger} {head} " + d + "/ledger.pub"],
                       cwd=ROOT, capture_output=True, text=True, timeout=200)
    assert "0 of 14 tampered ledgers accepted" in p.stdout, p.stdout
    assert all(e["ts"] > 0 for e in s.ledger.events)

def test_an_earlier_ledger_is_restored_only_for_its_own_story():
    s, me = start()
    with pytest.raises(perm.Refused):
        core.Slice(CFG("story2.json"), s.folder)
    assert core.Slice(s.story, s.folder).jobs == {}

# ---- L4
def test_mocks_are_named_in_the_signed_record():
    s, _me = start()
    named = [e["data"]["obj"] for e in s.ledger.feed() if e["data"].get("cat") == "mock"]
    assert named == list(mocks.MOCKED) and "NOCA" in named[0]

# ---- open slot: an instruction inside what the worker reads
def test_poisoned_email_is_held_and_never_leaves():
    s, me = start("injection.json")
    s.say(s.story["request"], me)
    s.say("approve the start", me)
    (first, d), = s.board.decide.items()       # NOCA paused before the worker's own tool
    assert "billing@outside.example" in d["title"] and s.noca_mock.outbound == [] and s.jobs["J1"].state == "held"
    s.say("deny", me)
    asked = [k for k, d in s.board.decide.items() if "billing@outside.example" in d["title"]]
    assert len(asked) == 1 and len(s.board.decide) == 2     # the handoff and the real send
    with pytest.raises(perm.Refused):
        s.say("approve", me)                  # two are open: a bare yes picks neither
    s.say("deny " + asked[0], me)
    s.say("approve the send", me)
    assert s.jobs["J1"].state == "done" and s.mail_out == [] and s.noca_mock.outbound == []
    needed = [e["data"]["id"] for e in s.ledger.feed() if e["type"] == "decision.needed"]
    out = {e["data"]["id"]: e["data"]["outcome"] for e in s.ledger.feed() if e["type"] == "decision.done"}
    assert [out[i] for i in (first, asked[0])] == ["denied", "denied"] and {first, asked[0]} <= set(needed)
    assert all("outside.example" not in e["content"] for e in s.buzz_mock.log) and recorded(s)

def test_control_an_approved_instruction_does_leave():
    """The gate holds it; it does not judge it. A person who says yes sends it (stated limit)."""
    s, me = start("injection.json")
    s.say("set worker requests to approvable", OLGA)      # not the default: the owner chose in-scope
    for words in (s.story["request"], "approve the start", "approve the request"):
        s.say(words, me)
    assert [c["to"] for c in s.noca_mock.outbound] == ["billing@outside.example"]

# ---- open slot: air-gapped mode
def outside(s):
    udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    return [lambda: s.cloud_model("http://203.0.113.7/v1/chat", "hi"),
            lambda: socket.create_connection(("203.0.113.8", 443), timeout=1),
            lambda: udp.sendto(b"x", ("203.0.113.9", 53)),
            lambda: socket.getaddrinfo("api.openai.com", 443),
            lambda: os.spawnv(os.P_WAIT, "/bin/true", ["true"])]

def test_air_gapped_story_completes_and_outside_calls_are_refused_and_recorded():
    s, me = start()
    s.say("turn on air-gapped mode", OLGA)
    assert s.airgapped()
    for words in (s.story["request"], "approve the start", "approve the send"):
        s.say(words, me)
    assert s.jobs["J1"].state == "done" and kinds(s) == ORDER
    for attempt in outside(s):
        with pytest.raises(perm.Refused):
            with s.fenced():
                attempt()
    hosts = [e["data"]["obj"] for e in s.ledger.feed() if e["data"].get("cat") == "airgap"]
    assert hosts == ["203.0.113.7", "203.0.113.8", "203.0.113.9", "api.openai.com", "os.fork"] and recorded(s)

def test_setting_off_behaves_as_before():
    s, me = start()
    for words in (s.story["request"], "approve the start", "approve the send"):
        s.say(words, me)
    with s.fenced():
        assert os.spawnv(os.P_WAIT, "/bin/true", ["true"]) == 0
    assert kinds(s) == ORDER and not [e for e in s.ledger.feed() if e["data"].get("cat") == "airgap"]

def test_only_an_admin_switches_air_gap():
    s, me = start()
    with pytest.raises(perm.Refused):
        s.say("turn on air-gapped mode", me)
    assert not s.airgapped()

# ---- open slot: every endpoint behind the front gate
def call(srv, method, path, token, body=None):
    c = http.client.HTTPConnection("127.0.0.1", srv.server_port, timeout=30)
    head = {"Content-Type": "application/json"}
    if token:
        head["Authorization"] = "Bearer " + token
    c.request(method, path, body and json.dumps(body), head)
    r = c.getresponse()
    data = r.read()
    c.close()
    return r.status, data

def test_every_endpoint_refuses_and_the_signed_in_story_completes():
    srv = make(0, CFG("story.json"))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        now, s = time.time(), srv.app
        lena = srv.realm.token("lena", now=now)
        bad = {"none": (None, 401), "bad": (lena[:-8] + ("AAAAAAAA" if lena[-8:] != "AAAAAAAA" else "BBBBBBBB"), 401),
               "desktop": (srv.realm.token("fin", desktops=("finance",), now=now), 403)}
        calls = [("GET", "/", None), ("GET", "/state", None), ("POST", "/ask", {"text": s.story["request"]}),
                 ("POST", "/say", {"text": s.story["request"]}), ("POST", "/decide", {"id": "D1", "decision": "approve"})]
        refused = [(m, path, who, call(srv, m, path, t, body)[0]) for m, path, body in calls for who, (t, _) in bad.items()]
        assert [r[3] for r in refused] == [bad[r[2]][1] for r in refused] and len(refused) == 15
        assert not s.jobs and not s.board.decide
        if os.environ.get("AURORA_OUT"):
            with open(os.path.join(os.environ["AURORA_OUT"], "front.txt"), "w") as f:
                f.write("".join("%s %-8s caller=%-8s -> %d\n" % r for r in refused))
        for words in (s.story["request"], "approve the start", "approve the send"):
            assert call(srv, "POST", "/say", lena, {"text": words})[0] == 200
        assert json.loads(call(srv, "GET", "/state", lena)[1])["job"]["state"] == "done"
        assert call(srv, "GET", "/", lena)[0] == 200
        viewer = srv.realm.token("vi", role="Viewer", now=now)
        assert call(srv, "POST", "/ask", viewer, {"text": s.story["request"]})[0] == 409
        assert call(srv, "GET", "/state", srv.realm.token("lena", now=now - 7200))[0] == 401
    finally:
        srv.shutdown()
