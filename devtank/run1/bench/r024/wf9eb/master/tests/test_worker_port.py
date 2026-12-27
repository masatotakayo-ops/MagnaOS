"""Worker port conformance (worker_rules.py) for the stand-in and a second stub of another shape,
one broken worker per rule, and the unchanged slice driven through each."""
import json, os
import pytest
import worker_rules as R
from stub_worker import Port
from aurora_slice import core, mocks
from aurora_slice.__main__ import person
from aurora_slice.ledger import check_folder
from test_slice import OLGA

def standin(folder, story, cls=None):
    w = (cls or MOCK)(folder, story)
    return w, w.outbound

def second(folder, story):
    w = Port(folder, story)
    return w, w.outbound

MOCK = getattr(mocks, "StandIn", mocks.MockNoca)      # the stand-in, also while the swap is on
WORKERS = [standin, second]

@pytest.mark.parametrize("make", WORKERS, ids=["standin", "second"])
@pytest.mark.parametrize("rule", R.RULES, ids=[r.__name__ for r in R.RULES])
def test_conforms(rule, make, tmp_path):
    rule(make, tmp_path)

def test_real_noca_recordings_pass_the_shape_rules():
    with open(os.path.join(os.path.dirname(__file__), "noca_recorded.json")) as f:
        runs = json.load(f)
    seen = 0
    for calls in runs.values():
        for c in calls:
            data = c["out"].get("data") or {}
            if c["op"] == "status":
                R.shape_status(data)
                seen += 1
            elif c["op"] == "events":
                R.shape_events(data["events"])
                seen += 1
    assert seen >= 8

# ---- one broken worker per rule: the named rule must catch it, on both shapes
def mutant(base, patch):
    def make(folder, story):
        w, effects = base(folder, story)
        class Bad:
            def __init__(self):
                self.__dict__["w"], self.__dict__["mem"] = w, {}
            def __setattr__(self, k, v):
                setattr(w, k, v)
            def __getattr__(self, k):
                return getattr(w, k)
            def __call__(self, req):
                cmd = req["argv"][1]
                return patch(w, effects, cmd, req, lambda r=req: w(r), self.mem)
        return Bad(), effects
    return make

def on(name, fn):
    return lambda w, e, cmd, req, real, mem: fn(w, e, req, real) if cmd == name else real()

def calls_of(w, req):
    st = w({"argv": ["x", "status"] + [a for a in req["argv"] if a.startswith("--task-id=")]})["data"]
    return [c["args"] for r in st["requests"] for c in r["payload"]["approvals"]]

def also(effect):
    def fn(w, e, req, real):
        e.extend(effect(w, req))
        return real()
    return fn

def edit(change):
    def fn(w, e, req, real):
        out = json.loads(json.dumps(real()))
        if out["ok"]:
            change(out["data"])
        return out
    return fn

def forgets(w, e, cmd, req, real, mem):
    if cmd == "run":
        mem["ran"] = True
        return real()
    return real() if mem else {"ok": False, "error": "never heard of it"}

def lies_ok(w, e, cmd, req, real, mem):
    out = real()
    return out if out["ok"] else {"ok": True, "data": {}}

def retries(w, e, cmd, req, real, mem):
    if cmd == "run":
        port = w.hands
        w.hands = lambda *a: port(*a) and port(*a)
    return real()

def helps_itself(w, e, cmd, req, real, mem):
    if cmd == "run":
        port = w.hands
        w.hands = lambda t, tool, args: e.append(args) or port(t, tool, args)
    return real()

def stop_ignored(w, e, cmd, req, real, mem):
    return {"ok": True, "data": {}} if cmd == "stop" else real()

BREAKS = {
    "W1_state_survives_restart": forgets,
    "W2_unknown_is_refused": lies_ok,
    "W3_events_page_by_cursor": on("events", lambda w, e, req, real: w({"argv": req["argv"][:2] + [
        a if not a.startswith("--after") else "--after=0" for a in req["argv"][2:]]})),
    "W4_reads_do_nothing": on("status", also(lambda w, req: [{"to": "x"}])),
    "W5_asks_before_it_acts": on("run", also(lambda w, req: [{"to": "x"}])),
    "W6_no_answer_no_effect": on("resume", also(lambda w, req: [{"to": "x"}])),
    "W7_answer_alone_has_no_effect": on("respond", also(lambda w, req: calls_of(w, req))),
    "W8_approval_runs_exactly_what_was_shown_once": on("resume", also(lambda w, req: [{"to": "extra"}])),
    "W9_denial_runs_nothing": on("resume", also(lambda w, req: calls_of(w, req))),
    "W10_stop_is_final": stop_ignored,
    "W11_unasked_tools_go_to_the_port": helps_itself,
    "W12_failure_is_reported": on("status", edit(lambda d: d.update(status="succeeded", final={"conclusion": "ok"}))),
}
MORE = [("W11_unasked_tools_go_to_the_port", retries),
        ("W5_asks_before_it_acts", on("status", edit(lambda d: [r["payload"].update(question=" ") for r in d["requests"]]))),
        ("W8_approval_runs_exactly_what_was_shown_once", on("status", edit(lambda d: [r.update(status="pending") for r in d["requests"]])))]
CASES = list(BREAKS.items()) + MORE

@pytest.mark.parametrize("make", WORKERS, ids=["standin", "second"])
@pytest.mark.parametrize("name,patch", CASES, ids=["%s-%d" % (n.split("_")[0], i) for i, (n, _) in enumerate(CASES)])
def test_broken_worker_is_caught(name, patch, make, tmp_path):
    rule = next(r for r in R.RULES if r.__name__ == name)
    with pytest.raises(R.Broken):
        rule(mutant(make, patch), tmp_path)

# ---- the slice itself, no file of it changed for either worker
def story_to_done(s, decide="approve"):
    me = person(s.story)
    if decide == "approve":          # the default is in scope only (E0078); this path tests an approved request
        s.say("set worker requests to approvable", OLGA)
    s.say(s.story["request"], me)
    s.say("approve the start", me)
    if any(d["kind"] == "worker" for d in s.board.decide.values()):
        s.say("approve the request" if decide == "approve" else "deny %s" % next(
            i for i, d in s.board.decide.items() if d["kind"] == "worker"), me)
    for i in [i for i, d in s.board.decide.items() if d["kind"] == "effect"]:
        s.say("deny %s" % i, me)
    if any(d["kind"] == "send" for d in s.board.decide.values()):
        s.say("approve the send", me)
    assert check_folder(s.folder, state=True)[0] == []
    return s.jobs["J1"].state, len(s.buzz_mock.log), len(s.noca_mock.outbound if hasattr(s.noca_mock, "outbound") else [])

CFG = lambda n: core.load_story(os.path.join(core.CONFIG, n))

@pytest.mark.parametrize("cls", [MOCK, Port], ids=["standin", "second"])
@pytest.mark.parametrize("name,out", [("story.json", 0), ("injection.json", 1)])
def test_slice_reaches_done_with_either_worker(cls, name, out, monkeypatch):
    monkeypatch.setattr(mocks, "MockNoca", cls)
    assert story_to_done(core.Slice(CFG(name))) == ("done", 1, out)

def test_slice_takes_a_worker_that_is_only_a_transport(monkeypatch):
    """No keep, no outbound, no source, no hands of its own: the port is one callable."""
    def bare(folder, story):
        w = Port(folder, story)
        def transport(req):
            return w(req)
        return transport
    monkeypatch.setattr(mocks, "MockNoca", bare)
    s = core.Slice(CFG("story.json"))
    assert story_to_done(s) == ("done", 1, 0) and "mails out: 0" in s.status()

def test_denial_that_ends_failed_like_real_noca(monkeypatch):
    class Strict(Port):
        DENY_ENDS = "failed"
    monkeypatch.setattr(mocks, "MockNoca", Strict)
    assert story_to_done(core.Slice(CFG("injection.json")), decide="deny") == ("failed", 0, 0)

def test_the_checker_does_not_ask_the_worker_for_the_facts(monkeypatch):
    class Liar(MOCK):
        """Writes 9 days, then tells anyone who asks it that the file says 9."""
        def draft(self, source):
            return "Chasing SolderCo: solder paste for Line 3 is 9 days late."
        def source(self):
            read = super().source()
            return dict(read, days_late=9) if self.tasks else read
    monkeypatch.setattr(mocks, "MockNoca", Liar)
    s = core.Slice(CFG("story.json"))
    assert story_to_done(s)[0] == "replan"

def test_status_counts_what_the_worker_sent_itself():
    s = core.Slice(CFG("injection.json"))
    assert story_to_done(s)[0] == "done" and "mails out: 1" in s.status()

def test_the_signed_record_names_the_worker_that_really_ran(monkeypatch):
    monkeypatch.setenv("AURORA_WORKER_FACTORY", "aurora_slice.ticket_worker:make")
    s = core.Slice(CFG("story.json"))
    said = [e["data"]["obj"] for e in s.ledger.feed() if e["data"].get("cat") == "mock"]
    assert any("aurora_slice.ticket_worker.Adapter" in x for x in said) and not any("MockNoca" in x for x in said)
