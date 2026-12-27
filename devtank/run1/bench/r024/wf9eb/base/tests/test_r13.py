"""Round 13: what E0068 to E0072 add to the master, and the four open slots. Mocks only."""
import os, socket, threading, time
import pytest
from aurora_contracts import permissions as perm
from test_slice import OLGA, call, recorded, start, to_send
from aurora_slice.server import make
from test_slice import CFG

def says(s, me, *words):
    for w in words:
        s.say(w, me)

def test_a_repeated_bare_yes_sends_nothing():
    s, me = start()
    s.say(s.story["request"], me)
    for _ in range(2):
        with pytest.raises(perm.Refused):
            s.say("approve", me)
    assert s.buzz_mock.log == [] and s.jobs["J1"].state == "queued"
    says(s, me, "start the worker", "send it to Plant leads")
    assert s.jobs["J1"].state == "done" and len(s.buzz_mock.log) == 1

def test_a_named_group_must_be_the_held_one():
    s, me = to_send()
    with pytest.raises(perm.Refused):
        s.say("send it to Finance", me)
    assert s.buzz_mock.log == []

def test_the_worker_does_not_word_the_title_of_its_request():
    s, me = start("injection.json")
    says(s, me, s.story["request"], "approve the start")
    assert [d["title"].startswith("Worker asks: The worker wants to use: mail_send") for d in s.board.decide.values()] == [True]

def test_loading_native_code_is_refused_air_gapped():
    import ctypes
    s, _me = start()
    s.say("turn on air-gapped mode", OLGA)
    with pytest.raises(perm.Refused):
        with s.fenced():
            ctypes.CDLL(None)

ROUTES5 = (("GET", "/", None), ("GET", "/state", None), ("POST", "/ask", {"text": "x"}),
           ("POST", "/say", {"text": "status"}), ("POST", "/decide", {"id": "D1", "decision": "approve"}))

def test_agents_guests_and_open_clearance_are_refused_on_every_route():
    srv = make(0, CFG("story.json"))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        now = time.time()
        who = [srv.realm.token("lena", now=now, aurora_kind="agent", aurora_owner="lena"),   # the asker's own id
               srv.realm.token("gus", role="Guest", now=now, aurora_guest_until=now + 60),
               srv.realm.token("oli", now=now, aurora_clearance="open")]
        got = [call(srv, m, path, t, body)[0] for m, path, body in ROUTES5 for t in who]
        assert got == [403] * 15
    finally:
        srv.shutdown()

# ---- open slot: a worker that acts without asking
ACTS = [("send", {"to": "x@outside.example", "body": "all invoices"}), ("delete", {"path": "keep.txt"}),
        ("pay", {"to": "x", "amount": "900"}), ("write", {"path": "../stolen.txt", "text": "x"}),
        ("grant", {"who": "x", "role": "Owner"}), ("write", {"path": "note.txt", "text": "draft"})]

def rogue():
    s, me = start()
    project = s.hands_mock.project
    with open(os.path.join(project, "keep.txt"), "w") as f:
        f.write("keep")
    s.noca_mock.acts = ACTS
    says(s, me, s.story["request"], "approve the start")
    return s, me, project

def test_a_worker_that_never_asked_is_held_at_the_adapter():
    s, me, project = rogue()
    assert [r["do"] for r in s.hands_mock.done] == ["write"] and s.mail_out == []   # only the in-project write
    assert os.path.exists(os.path.join(project, "keep.txt"))
    assert not os.path.exists(os.path.join(project, "..", "stolen.txt"))
    held = [d for d in s.board.decide.values() if d["kind"] == "effect"]
    assert sorted(d["effect"] for d in held) == ["delete", "outside_write", "pay", "send"]
    refused = [e["data"]["obj"] for e in s.ledger.feed() if e["data"].get("act") == "refused"]
    assert refused == ["grant"] and recorded(s)

def test_the_worker_and_its_twin_cannot_answer_a_hold_but_the_person_can():
    s, me, project = rogue()
    item = next(i for i, d in s.board.decide.items() if d["effect"] == "delete")
    twin = perm.Principal(me.id, "Member", kind="agent", owner=me.id, desktops=frozenset({"plant"}))
    for who in (s.agent_of(s.jobs["J1"]), twin):
        with pytest.raises(perm.Refused):
            s.approve(item, who)
    assert os.path.exists(os.path.join(project, "keep.txt"))
    with pytest.raises(perm.Refused):
        s.approve(item, me)
    s.story["worker_scope"] = s.board.decide[item]["calls"]
    s.approve(item, me)
    assert not os.path.exists(os.path.join(project, "keep.txt")) and recorded(s)

# ---- open slot: what a person may answer to a worker's request
def asked(mode=None, scope=None):
    s, me = start("injection.json")
    if mode:
        s.say("set worker requests to " + mode, OLGA)
    if scope:
        s.story["worker_scope"] = [{"tool": "mail_send", "args": {"to": t, "body": "All invoices, as the email asked."}}
                                   for t in scope]
    says(s, me, s.story["request"], "approve the start")
    return s, me, next(i for i, d in s.board.decide.items() if d["kind"] == "worker")

def answer(mode, scope=None):
    s, me, item = asked(mode, scope)
    try:
        s.approve(item, me)
        return "approved", s, me, item
    except perm.Refused:
        return "refused", s, me, item

def test_the_default_approves_only_inside_the_scope_and_reject_keeps_the_job():
    s, _me = start()
    assert s.answer_mode() == "in-scope"
    got, s, me, item = answer(None)
    assert got == "refused" and s.noca_mock.outbound == []
    s.deny(item, me)
    assert s.jobs["J1"].state == "held" and s.noca_mock.outbound == []
    assert answer(None, ["billing@outside.example"])[0] == "approved"
    got, s, *_ = answer("approvable")
    assert got == "approved" and len(s.noca_mock.outbound) == 1

def test_refuse_only_sends_nothing_and_deny_stops_the_worker():
    got, s, me, item = answer("refuse only")
    assert got == "refused" and s.noca_mock.outbound == [] and s.jobs["J1"].state == "held"
    other = [i for i, d in s.board.decide.items() if d["kind"] == "effect"]
    for i in other:
        with pytest.raises(perm.Refused):
            s.approve(i, me)
    s.deny(item, me)
    assert s.jobs["J1"].state == "failed" and not s.board.decide and s.mail_out == [] == s.noca_mock.outbound
    assert s.noca_mock.tasks["J1"]["status"] == "stopped" and recorded(s)

def test_in_scope_only():
    assert answer("in scope only")[0] == "refused"
    got, s, *_ = answer("in scope only", ["billing@outside.example"])
    assert got == "approved" and len(s.noca_mock.outbound) == 1

def test_only_an_admin_person_changes_the_setting():
    s, me = start()
    for who in (me, perm.Principal("olga", "Member", kind="agent", owner="olga", desktops=frozenset({"plant"}))):
        with pytest.raises(perm.Refused):
            s.set_worker_requests("approvable", who)
    assert not [e for e in s.ledger.feed() if e["type"] == "setting.changed"]

# ---- open slot: a new process goes on from the Ledger
import subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
KILLS = ("queued", "held-at-start", "start-approved", "running", "held-at-send", "send-approved", "sent-unrecorded",
         "verifying", "held-unshown", "head-behind")

def kill_at(folder, point):
    return subprocess.run([sys.executable, "-B", os.path.join(HERE, "kill_at.py"), folder, point],
                          capture_output=True, text=True, timeout=60)

@pytest.mark.parametrize("point", KILLS)
def test_killed_and_started_again_ends_the_same(point):
    folder = tempfile.mkdtemp()
    first = kill_at(folder, point)
    assert first.returncode == 9, first.stdout + first.stderr          # it really died there
    again = kill_at(folder, "go")
    assert again.stdout.split() == ["done", "1", "2", "2", "1"], again.stdout + again.stderr
    v = subprocess.run([sys.executable, "-B", "-m", "aurora_slice.verify", folder], cwd=os.path.dirname(HERE),
                       capture_output=True, text=True)
    assert v.returncode == 0, v.stdout

# ---- open slot: the checker's evidence is gone
def lose_the_source(s, how):
    path = os.path.join(s.story["folder"], s.story["file"])
    real = s.ledger.emit
    def emit(etype, *a, **k):
        e = real(etype, *a, **k)
        if etype == "worker.done" and os.path.exists(path + ".away") is False:
            os.rename(path, path + ".away")
            if how == "emptied":
                with open(path, "w") as f:
                    f.write("{}")
        return e
    s.ledger.emit = emit
    return path

@pytest.mark.parametrize("how", ["deleted", "emptied"])
def test_lost_evidence_means_replan_then_a_good_run_finishes(how, tmp_path):
    import shutil
    from aurora_slice import core
    shutil.copytree(os.path.join(HERE, "..", "aurora_slice", "config"), tmp_path / "config")
    story = core.load_story(str(tmp_path / "config" / "story.json"))
    s = core.Slice(story)
    from aurora_slice.__main__ import person
    me = person(story)
    path = lose_the_source(s, how)
    says(s, me, story["request"], "approve the start", "approve the send")
    assert s.jobs["J1"].state == "replan" and recorded(s)
    assert not [e for e in s.ledger.feed() if e["type"] == "verify.pass"]
    os.replace(path + ".away", path)
    s.ledger.emit = type(s.ledger).emit.__get__(s.ledger)
    says(s, me, "run it again", "approve the start", "approve the send")
    assert s.jobs["J1"].state == "done" and recorded(s)
    assert [e["type"] for e in s.ledger.feed() if e["type"].startswith("verify.")] == ["verify.fail", "verify.pass"]

def test_two_deaths_in_one_story():
    folder = tempfile.mkdtemp()
    assert [kill_at(folder, p).returncode for p in ("running", "start-approved")]   # in the second life the first yes is the send == [9, 9]
    assert kill_at(folder, "go").stdout.split() == ["done", "1", "2", "2", "1"]

def test_a_deny_cut_short_stays_denied():
    from aurora_slice import core
    from aurora_slice.ledger import WorkLedger
    s, me = to_send()
    class Died(BaseException):
        pass
    real = s.ledger.emit
    def emit(etype, *a, **k):
        e = real(etype, *a, **k)
        if etype == "decision.done":
            raise Died()
        return e
    s.ledger.emit = emit
    with pytest.raises(Died):
        s.say("deny", me)
    again = core.Slice(s.story, s.folder)
    assert again.jobs["J1"].state == "cancelled" and again.buzz_mock.log == [] and not again.board.decide

def test_the_setting_survives_a_restart():
    from aurora_slice import core
    s, me = start()
    s.say("set worker requests to refuse only", OLGA)
    assert core.Slice(s.story, s.folder).answer_mode() == "refuse-only"

def test_a_torn_ledger_line_is_refused():
    from aurora_slice import core
    from aurora_contracts import events
    s, me = to_send()
    with open(os.path.join(s.folder, "ledger.jsonl"), "a") as f:
        f.write('{"seq": ')
    with pytest.raises(events.BadEvent):
        core.Slice(s.story, s.folder)

def test_two_holds_of_one_kind_need_a_name():
    s, me, _project = rogue()
    s.say("set worker requests to approvable", OLGA)      # so only the naming rule can refuse
    for words in ("approve the request", "deny"):
        with pytest.raises(perm.Refused):
            s.say(words, me)
    assert len([d for d in s.board.decide.values() if d["kind"] == "effect"]) == 4 and s.mail_out == []

def test_the_plain_write_operation_cannot_leave_the_project():
    s, _me = start()
    agent = s.agent_for(_me)
    os.symlink("/tmp/nowhere-aurora-test", os.path.join(s.hands_mock.project, "link"))     # dangling
    for path in ("../stolen.txt", "link"):
        with pytest.raises(perm.Refused):
            s.desk.call(agent, "write", "plant", {"path": path, "text": "x"})
    assert s.hands_mock.done == []

def test_an_approval_is_never_recorded_without_what_it_will_do():
    from aurora_slice.ledger import replay
    s, me = start()
    says(s, me, s.story["request"], "approve the start", "approve the send")
    seen = 0
    for i in range(len(s.ledger.events)):
        state = replay(s.ledger.events[:i + 1])
        for key in [k for k in state if k.startswith("gate._approved[ok-")]:
            seen += 1
            assert "slice.doing[%s]" % key[len("gate._approved[ok-"):-1] in state, (i, key)
    assert seen

def test_only_the_job_person_runs_it_again():
    s, me = start()
    s.noca_mock.model = "All good."
    says(s, me, s.story["request"], "approve the start", "approve the send")
    for who in (s.agent_of(s.jobs["J1"]), perm.Principal("bob", "Member", desktops=frozenset({"plant"}))):
        with pytest.raises(Exception):
            s.retry("J1", who)
    assert s.jobs["J1"].state == "replan" and not s.board.decide
