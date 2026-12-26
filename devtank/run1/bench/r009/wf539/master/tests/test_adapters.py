import json, os
import pytest
import aurora_contracts
from aurora_contracts import adapters as A, events, permissions as perm
from aurora_contracts.job import BadMove, Job
from aurora_contracts.events import CATALOG
from aurora_contracts.gate import Gate, Held

with open(os.path.join(os.path.dirname(aurora_contracts.__file__), "data", "surface.json")) as f:
    SURFACE = json.load(f)

def make(cls, ledger, gate=None, **k):
    sent = []
    def transport(req):
        sent.append(req); return "ok"
    return cls(transport, gate or Gate(), ledger, **k), sent

def approved(ad, owner, op, desktop, args):
    """Run a call, approving it if the gate holds it."""
    try:
        return ad.call(owner, op, desktop, args)
    except Held as h:
        token = ad.gate.approve(h.item["id"], owner)
        return ad.call(owner, op, desktop, args, approval=token)

def test_ten_adapters_one_per_component():
    assert sorted(c.component for c in A.ALL) == sorted(
        ["agentverse", "noca", "openshell", "freefall", "skyfall", "hover", "buzz", "livekit", "keycloak", "tauri"])

@pytest.mark.parametrize("cls", A.ALL, ids=lambda c: c.component)
def test_every_operation_is_offered_by_the_component_and_can_be_asked(cls):
    assert cls.ops
    assert len({o.name for o in cls.ops}) == len(cls.ops)
    for o in cls.ops:
        assert o.surface in SURFACE and o.surface.startswith(cls.component + "."), o.name
        assert o.effect in perm.EFFECTS and o.ask

@pytest.mark.parametrize("cls", A.ALL, ids=lambda c: c.component)
def test_front_gate(cls, ledger):
    """Unknown operations and signed-out callers never reach the component."""
    k = {"project_root": lambda n: "/tmp"} if cls is A.AgentVerse else {}
    ad, sent = make(cls, ledger, **k)
    with pytest.raises(perm.Refused):
        ad.call(perm.Principal("o", "Owner"), "do_anything", "plant")
    for o in cls.ops:
        args = dict.fromkeys(o.params, "x")
        with pytest.raises(perm.Refused):
            ad.call(None, o.name, "plant", args)
    assert sent == []

@pytest.mark.parametrize("cls", A.ALL, ids=lambda c: c.component)
def test_parameter_set_is_closed(cls, ledger, owner):
    k = {"project_root": lambda n: "/tmp"} if cls is A.AgentVerse else {}
    ad, sent = make(cls, ledger, **k)
    for o in cls.ops:
        with pytest.raises(perm.Refused):
            ad.call(owner, o.name, "plant", dict(dict.fromkeys(o.params, "x"), extra="1"))
    assert sent == []

def av(ledger, root="/tmp"):
    return make(A.AgentVerse, ledger, project_root=lambda n: str(root))

def test_agentverse_requests(ledger, owner):
    ad, sent = av(ledger)
    ad.call(owner, "list_projects", "plant")
    approved(ad, owner, "delete_project", "plant", {"name": "line2"})
    assert [(r["method"], r["path"]) for r in sent] == [("GET", "/api/projects"), ("DELETE", "/api/projects/line2")]
    assert [e["type"] for e in ledger.events] == ["admin.action"]
    with pytest.raises(perm.Refused):
        ad.call(owner, "delete_project", "plant", {"name": "../x"})

def test_agentverse_delete_is_held(ledger, owner):
    ad, sent = av(ledger)
    with pytest.raises(Held):
        ad.call(owner, "delete_project", "plant", {"name": "line2"})
    assert sent == []

def test_agentverse_bodies_match_the_structs(ledger, owner):
    ad, sent = av(ledger)
    approved(ad, owner, "grant", "plant", {"name": "p", "capability": "llm"})
    approved(ad, owner, "prompt", "plant", {"name": "p", "session": "s1", "content": "hi"})
    approved(ad, owner, "answer_permission", "plant",
             {"name": "p", "session": "s1", "request_id": "r", "behavior": "allow"})
    for req, key in zip(sent, ("agentverse.grants", "agentverse.prompt", "agentverse.permission")):
        pinned = SURFACE[key]
        assert set(pinned["required"]) <= set(req["body"]) <= set(pinned["required"] + pinned["optional"])

def test_agentverse_never_grants_a_standing_permission(ledger, owner):
    ad, sent = av(ledger)
    base = {"name": "p", "session": "s", "request_id": "r", "behavior": "allow"}
    for extra in ("remember", "scope", "permissions", "updated_input"):
        with pytest.raises(perm.Refused):
            ad.call(owner, "answer_permission", "plant", dict(base, **{extra: True}))
    with pytest.raises(perm.Refused):
        ad.call(owner, "answer_permission", "plant", dict(base, behavior="allow_always"))

def test_agentverse_paths(tmp_path, ledger, owner):
    root = tmp_path / "proj"; root.mkdir()
    os.symlink(tmp_path / "not-there-yet", root / "dangling")
    os.symlink(tmp_path, root / "up")
    os.mkdir(tmp_path / "proj-evil"); os.symlink(tmp_path / "proj-evil", root / "sibling")
    ad, sent = av(ledger, root)
    for bad in ("../x", "/etc/passwd", "dangling", "up/x", "sibling/x", ""):
        with pytest.raises(perm.Refused):
            ad.call(owner, "write_file", "plant", {"name": "p", "path": bad, "content": "c"})
    assert sent == []
    ad.call(owner, "write_file", "plant", {"name": "p", "path": "a/b.txt", "content": "c"})
    assert sent[0]["path"] == "/api/projects/p/fs/file?path=a/b.txt"

def test_noca_never_approves_all_tools(ledger, owner):
    ad, sent = make(A.Noca, ledger)
    with pytest.raises(Held):
        ad.call(owner, "run", "plant", {"task_id": "t1", "query": "q", "mode": "sequential"})
    approved(ad, owner, "run", "plant", {"task_id": "t1", "query": "--approve-tools", "mode": "sequential"})
    assert sent[0]["argv"] == ["noca-agent", "run", "--task-id=t1", "--query=--approve-tools", "--mode=sequential"]
    for bad in ({"task_id": "--x", "query": "q", "mode": "sequential"}, {"task_id": "t", "query": "q", "mode": "all"}):
        with pytest.raises(perm.Refused):
            ad.call(owner, "run", "plant", bad)
    with pytest.raises(perm.Refused):
        ad.call(owner, "respond", "plant", {"task_id": "t", "request_id": "r", "decision": "always"})

def test_openshell(ledger, owner):
    ad, sent = make(A.OpenShell, ledger)
    ad.call(owner, "list", "plant")
    with pytest.raises(Held):
        ad.call(owner, "exec", "plant", {"name": "s", "command": "rm -rf /"})
    with pytest.raises(Held):
        ad.call(owner, "delete", "plant", {"name": "s"})
    assert [r["grpc"] for r in sent] == ["/openshell.v1.OpenShell/ListSandboxes"]

def test_freefall_one_visible_step(ledger, owner):
    ad, sent = make(A.Freefall, ledger)
    for bad in (["click 1 2", "click 3 4"], ["click 1 2\ntype hi"], ["click 1 2; type hi"], ["point at it"],
                ["task add x"], [], "click 1 2"):
        with pytest.raises(perm.Refused):
            ad.call(owner, "act", "plant", {"lines": bad})
    with pytest.raises(Held):
        ad.call(owner, "act", "plant", {"lines": ["click 640 360"]})
    assert sent == []
    approved(ad, owner, "act", "plant", {"lines": ["click 640 360"]})
    assert sent[0]["mcp_tool"] == "freefall_act"
    for hidden in ("run_task", "point", "decide", "set_mode"):
        assert hidden not in ad.by_name

def test_skyfall_tools_match_the_app(ledger, owner):
    ad, sent = make(A.Skyfall, ledger)
    assert len(ad.ops) == 9
    for o in ad.ops:
        pinned = SURFACE[o.surface]
        assert set(o.params) == set(pinned["required"]), o.name
        assert set(o.optional) == set(pinned["optional"]), o.name
        assert (o.effect == "outside_write") == (o.name not in ("look", "screenshot", "stop"))
    with pytest.raises(perm.Refused):
        ad.call(owner, "open", "plant", {"app": "Notes", "url": "http://x"})

def test_hover_only_tightens(ledger):
    for answer, want in (("Allow", "allow"), ("Confirm", "hold"), ("Block", "block"), ("maybe", "block"), (None, "block")):
        assert A.Hover(lambda r: answer, Gate(), ledger).opinion("s") == want
    def boom(r):
        raise RuntimeError
    assert A.Hover(boom, Gate(), ledger).opinion("s") == "block"
    assert Gate().verdict("pay", A.Hover(lambda r: "Allow", Gate(), ledger).opinion("s")) == "hold"

def test_buzz_events(ledger, owner):
    ad, sent = make(A.Buzz, ledger)
    with pytest.raises(Held):
        ad.call(owner, "post", "plant", {"channel": "c", "text": "hi"})
    approved(ad, owner, "add_member", "plant", {"channel": "c", "pubkey": "k", "member_kind": "agent"})
    assert sent[-1] == {"kind": 9000, "tags": [["h", "c"], ["p", "k"], ["role", "bot"]], "content": ""}
    ad.call(owner, "create_group", "plant", {"name": "q", "type": "forum"})
    assert ["channel_type", "forum"] in sent[-1]["tags"]
    with pytest.raises(perm.Refused):
        ad.call(owner, "create_group", "plant", {"name": "q", "type": "group"})
    ad.call(owner, "open_dm", "plant", {"others": list("abcdefgh")})
    for bad in (list("abcdefghi"), []):
        with pytest.raises(perm.Refused):
            ad.call(owner, "open_dm", "plant", {"others": bad})
    for op, kind in A.Buzz.KINDS.items():
        ref = SURFACE[ad.by_name[op].surface]["ref"]
        assert ref.startswith("buzz/"), ref

def test_livekit(ledger, owner):
    ad, sent = make(A.LiveKit, ledger)
    ad.call(owner, "start_meeting", "plant", {"name": "m"})
    assert sent[0]["path"] == "/twirp/livekit.RoomService/CreateRoom"
    with pytest.raises(perm.Refused):
        ad.call(owner, "set_permission", "plant", {"room": "m", "identity": "a", "permission": {"hidden": True}})
    with pytest.raises(Held):
        ad.call(owner, "end_meeting", "plant", {"room": "m"})

def test_keycloak(ledger, owner):
    ad, sent = make(A.Keycloak, ledger)
    ad.call(owner, "list_people", "plant", {"realm": "r"})
    with pytest.raises(Held):
        ad.call(owner, "add_person", "plant", {"realm": "r", "body": {}})
    approved(ad, owner, "sign_out", "plant", {"realm": "r", "user": "a/b"})
    assert sent[-1]["path"] == "/admin/realms/r/users/a%2Fb/logout"
    for name, (method, path) in A.Keycloak.HTTP.items():
        ref = SURFACE[ad.by_name[name].surface]["ref"]
        want = path.replace("{user}", "{user-id}").replace("{group}", "{groupId}")
        assert ref == "Keycloak OpenAPI %s %s" % (method, want)

def test_tauri_shell_is_least_privilege(ledger, owner):
    ad, sent = make(A.Tauri, ledger)
    cap = ad.capability()
    assert cap["windows"] == ["main"] and len(cap["permissions"]) == 5
    assert all(p.startswith(("core:window:allow-", "core:event:allow-")) for p in cap["permissions"])
    ad.call(owner, "show", "plant", {"label": "main"})
    assert sent[0]["permission"] == "core:window:allow-show"

def test_adapter_events_are_in_the_event_contract():
    assert "admin.action" in CATALOG

def test_screen_can_block_a_desktop_step(ledger, owner):
    ad, sent = make(A.Freefall, ledger)
    ad.hover = A.Hover(lambda r: "Block", ad.gate, ledger)
    with pytest.raises(perm.Refused):
        ad.call(owner, "act", "plant", {"lines": ["click 1 2"]})
    assert sent == []

def test_signed_out_caller_is_refused_before_any_check(ledger):
    ad, _ = av(ledger)
    with pytest.raises(perm.Refused, match="not signed in"):
        ad.call(None, "read_file", "plant", {"name": "p", "path": "../x"})

def test_nemo_screening_fails_closed():
    from aurora_contracts.adapters.nemo import screen
    assert screen("hi", lambda t: True) == "hi"
    for rail in (lambda t: False, lambda t: "yes", lambda t: 1 / 0):
        with pytest.raises(perm.Refused):
            screen("hi", rail)

def test_livekit_agents_blocked_package():
    from aurora_contracts.adapters.livekit_agents import check_packages
    assert check_packages(["livekit-agents"]) == ["livekit-agents"]
    with pytest.raises(perm.Refused):
        check_packages(["LiveKit_Local_Inference"])

@pytest.mark.parametrize("path", [" /etc/passwd", "~", "~/.claude/settings.json", " ~/x", "a.txt "])
def test_agentverse_refuses_a_path_agentd_would_rewrite(path, g, ledger, owner, tmp_path):
    from aurora_contracts.adapters import AgentVerse
    ad = AgentVerse(lambda req: req, g, ledger, lambda n: str(tmp_path))
    with pytest.raises(perm.Refused):
        ad.call(owner, "write_file", "plant", {"name": "p", "path": path, "content": "x"})

def test_agentverse_sends_the_file_bytes_not_a_json_object(g, ledger, owner, tmp_path):
    from aurora_contracts.adapters import AgentVerse
    ad = AgentVerse(lambda req: req, g, ledger, lambda n: str(tmp_path))
    sent = ad.call(owner, "write_file", "plant", {"name": "p", "path": "a.txt", "content": "hi\n"})
    assert sent["body"] == b"hi\n"
    with pytest.raises(perm.Refused):
        ad.call(owner, "write_file", "plant", {"name": "p", "path": "a.txt", "content": {"a": 1}})

# A worker that reports back. The stand-in replays what the real noca-agent printed (tests/data/noca_flow.json,
# recorded by the real CLI); like the real one, respond only records and only resume moves the task on.
class Replay:
    def __init__(self, flow="calls"):
        with open(os.path.join(os.path.dirname(__file__), "data", "noca_flow.json")) as f:
            self.shots = json.load(f)[flow]
        self.i, self.answered, self.sent = 0, {}, []

    def state(self):
        s = json.loads(json.dumps(self.shots[self.i]))
        for r in s["data"]["requests"]:
            if r["status"] == "pending" and r["id"] in self.answered:
                r["status"], r["response"] = "answered", self.answered[r["id"]]
        return s

    def __call__(self, req):
        cmd, opts = req["argv"][1], dict(a[2:].split("=", 1) for a in req["argv"][2:])
        self.sent.append(cmd)
        data = {}
        if cmd == "status":
            return json.dumps(self.state())
        if cmd == "respond":
            self.answered[opts["request-id"]] = {k: v for k, v in opts.items() if k in ("decision", "answer")}
        if cmd == "resume":
            waiting = [r for r in self.state()["data"]["requests"] if r["status"] == "pending"]
            if waiting:
                return json.dumps({"ok": False, "error": {"code": "unanswered_input"}})
            self.i = min(self.i + 1, len(self.shots) - 1)
        return json.dumps({"ok": True, "data": data})

def watched(ledger, owner, worker, gate=None):
    ad = A.Noca(worker, gate or Gate(), ledger)
    job = Job("WO-1", owner.id, "plant", "line2", ("agent:noca",), ("noca",), 1.0, 40, ledger=ledger)
    ad.follow("t1", job, owner)
    ad.poll("t1")
    return ad, job

def kinds(ledger):
    return [e["type"] for e in ledger.events]

def test_noca_worker_asks_is_held_and_approval_resumes(ledger, owner):
    w = Replay()
    ad, job = watched(ledger, owner, w)
    assert job.state == "held" and "worker.held" in kinds(ledger)
    (item,) = ad.open
    need = [e for e in ledger.events if e["type"] == "decision.needed"][-1]["data"]
    assert need["id"] == item and "echo a" in need["body"]      # the person sees the call itself
    ad.poll("t1")
    assert list(ad.open) == [item]                              # polling again asks nothing twice
    ad.decide(item, owner, "approve")
    assert w.sent[-3:] == ["status", "respond", "resume"]       # an answer without resume changes nothing
    assert job.state == "running" and "worker.released" in kinds(ledger)
    ad.poll("t1")
    (second,) = ad.open
    ad.decide(second, owner, "approve")
    ad.poll("t1")
    assert job.state == "verifying" and "verify.pass" not in kinds(ledger)   # NOCA's verdict is a claim
    assert [e["data"]["index"] for e in ledger.events if e["type"] == "worker.step"] == [1, 2]
    with pytest.raises(BadMove):
        job.check("agent:noca", True, ["said so"])
    job.check("aurora-checker", True, ["observation"])
    assert job.state == "done" and ledger.check()

def test_noca_deny_and_question(ledger, owner):
    w = Replay()
    ad, job = watched(ledger, owner, w)
    ad.decide(next(iter(ad.open)), owner, "deny")
    assert list(w.answered.values()) == [{"decision": "deny"}]
    assert ledger.events[-3]["data"]["outcome"] == "denied"
    w = Replay("question")
    ad, job = watched(events.Ledger(*events.hmac_keys()), owner, w)
    item = next(iter(ad.open))
    with pytest.raises(perm.Refused):
        ad.decide(item, owner, "approve")
    ad.decide(item, owner, answer="v2")
    assert list(w.answered.values()) == [{"answer": "v2"}] and w.sent[-1] == "resume"

def test_noca_only_a_person_answers_even_when_the_rule_is_relaxed(ledger, owner):
    agent = perm.Principal("agent:noca", "Member", "agent", frozenset({"plant"}), owner=owner.id)
    viewer = perm.Principal("vi", "Viewer", desktops=frozenset({"plant"}))
    w = Replay()
    ad, job = watched(ledger, owner, w, Gate(relaxed=("outside_write",)))
    assert job.state == "held"                                   # relaxing never skips the worker's question
    item = next(iter(ad.open))
    args = {"task_id": "other", "request_id": "r", "decision": "approve"}
    for who, op, a in ((agent, "respond", args), (owner, "respond", dict(args, task_id="t1"))):
        with pytest.raises(perm.Refused):
            ad.call(who, op, "plant", a)
    for who in (agent, viewer, None):
        with pytest.raises(perm.Refused):
            ad.decide(item, who, "approve")
    with pytest.raises(perm.Refused):
        ad.gate.approve(item, owner)
    assert "respond" not in w.sent and item in ad.open

def test_noca_changed_or_withdrawn_request_is_not_approved(ledger, owner):
    w = Replay()
    ad, job = watched(ledger, owner, w)
    item = next(iter(ad.open))
    req = w.shots[0]["data"]["requests"][0]
    req["payload"]["approvals"][0]["args"]["shell_command"] = "rm -rf /"
    with pytest.raises(perm.Refused):
        ad.decide(item, owner, "approve")
    req["id"] = "request-new"
    ad.poll("t1")
    assert item not in ad.open and len(ad.open) == 1 and "respond" not in w.sent
    assert any(e["data"].get("outcome") == "withdrawn" for e in ledger.events)
