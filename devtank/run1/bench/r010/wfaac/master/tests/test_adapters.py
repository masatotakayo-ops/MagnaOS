import json, os
import pytest
import aurora_contracts
from aurora_contracts import adapters as A, permissions as perm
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
    ad, sent = make(A.Buzz, ledger, places={"c": perm.Place("plant")})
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
    for op in ad.by_name:
        ref = SURFACE[ad.by_name[op].surface]["ref"]
        assert ref.startswith("buzz/"), ref

def test_livekit(ledger, owner):
    ad, sent = make(A.LiveKit, ledger, places={"m": perm.Place("plant")})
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


import threading, http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

P = perm.Principal
PLANT = frozenset({"plant"})
PER, SOON = "Personnel: confidential", 4e9

def who(role, kind="person", **k):
    k.setdefault("desktops", PLANT)
    if role == "Guest":
        k.setdefault("expires", SOON)
    return P("u", role, kind=kind, owner="mo" if kind == "agent" else "", **k)

# ---- the same rules at the adapter, over a real socket: the mock relay asks nobody who they are ----
PLACES = {"general": perm.Place("plant"),
          "personnel": perm.Place("plant", PER, private=True, members=frozenset({"u"})),
          "invited": perm.Place("plant", members=frozenset({"u"})),
          "private": perm.Place("plant", private=True),
          "treasury": perm.Place("finance", "Finance: restricted", private=True, members=frozenset({"u"}))}

class Relay(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        self.server.seen.append(self.rfile.read(int(self.headers["Content-Length"])))
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()

@pytest.fixture
def relay(ledger):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Relay)
    srv.seen = []
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    def send(event):
        c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=5)
        c.request("POST", "/events", json.dumps(event))
        assert c.getresponse().status == 200
        c.close()
    yield A.Buzz(send, Gate(), ledger, places=PLACES), A.LiveKit(send, Gate(), ledger, places=PLACES), srv.seen
    srv.shutdown()
    srv.server_close()

POST = {"channel": "general", "text": "salaries"}
BOT = who("Member", "agent")
CLEARED = who("Member", "agent", grants=frozenset({PER}))
REFUSED = [
    ("guest reads a classified group", who("Guest", grants=frozenset({PER})), "read_group", {"channel": "personnel"}, {}),
    ("guest writes a classified group", who("Guest"), "post", {"channel": "personnel", "text": "x"}, {}),
    ("guest reads a group not invited to", who("Guest"), "read_group", {"channel": "general"}, {}),
    ("viewer posts", who("Viewer"), "post", POST, {}),
    ("agent without clearance, confidential artifact, open group", BOT, "post", POST, {"data_class": PER}),
    ("same with a level label", BOT, "canvas", POST, {"data_class": "confidential"}),
    ("cleared agent writes an open group", CLEARED, "post", POST, {}),
    ("cleared agent reacts in an open group", CLEARED, "react", {"channel": "general", "event": "e", "emoji": "ok"}, {}),
    ("cleared agent opens a direct message", CLEARED, "open_dm", {"others": ["k"]}, {}),
    ("person moves a confidential artifact to an open group", who("Member", grants=frozenset({PER})), "post", POST, {"data_class": PER}),
    ("agent reads without clearance", BOT, "read_group", {"channel": "personnel"}, {}),
    ("caller relabels the place", who("Owner"), "post", POST, {"target_class": "open"}),
    ("unknown channel", who("Owner"), "post", {"channel": "nowhere", "text": "x"}, {}),
    ("another desktop named as own", who("Member"), "read_group", {"channel": "treasury"}, {}),
    ("private group, not a member", P("z", "Owner"), "read_group", {"channel": "private"}, {}),
]

@pytest.mark.parametrize("name,p,op,args,extra", REFUSED, ids=[r[0] for r in REFUSED])
def test_refused_before_the_relay(relay, name, p, op, args, extra):
    buzz, _, seen = relay
    with pytest.raises(perm.Refused):
        buzz.call(p, op, "plant", args, **extra)
    assert seen == []

@pytest.mark.parametrize("p,op,args", [
    (who("Guest"), "read_group", {"channel": "invited"}),
    (who("Viewer"), "read_group", {"channel": "general"}),
    (BOT, "read_group", {"channel": "general"}),
    (CLEARED, "read_group", {"channel": "personnel"}),
], ids=["invited guest", "viewer", "agent", "cleared agent"])
def test_allowed_reads_reach_the_relay(relay, p, op, args):
    buzz, _, seen = relay
    buzz.call(p, op, "plant", args)
    assert len(seen) == 1

def test_cleared_agent_posts_in_its_own_group_after_approval(relay):
    buzz, _, seen = relay
    args = {"channel": "personnel", "text": "rota"}
    with pytest.raises(Held) as h:
        buzz.call(CLEARED, "post", "plant", args, data_class=PER)
    token = buzz.gate.approve(h.value.item["id"], P("mo", "Member", desktops=PLANT, grants=frozenset({PER})))
    assert seen == []
    buzz.call(CLEARED, "post", "plant", args, approval=token, data_class=PER)
    assert len(seen) == 1

def test_meetings_use_the_same_places(relay):
    _, kit, seen = relay
    for p in (who("Guest"), BOT):
        with pytest.raises(perm.Refused):
            kit.call(p, "who_is_there", "plant", {"room": "personnel"})
    assert seen == []
    kit.call(CLEARED, "who_is_there", "plant", {"room": "personnel"})
    assert len(seen) == 1

# ---- clearance of the joiner and of the approver, over the same socket ----
def person(role="Member", kind="person", **k):
    return who(role, kind, **k)

PER_P = frozenset({PER})
DIRECTORY = {"plain": person(), "conf": person(clearance="confidential"), "top": person(clearance="restricted"),
             "hr": person(grants=PER_P), "guest": person("Guest", grants=PER_P),
             "bot": person(kind="agent"), "botconf": person(kind="agent", clearance="confidential"),
             "bothr": person(kind="agent", grants=PER_P)}
ADDER = P("u", "Owner", clearance="restricted", grants=PER_P)
#          joiner: (confidential group, restricted group, Personnel group)   1 = may be added
JOIN = {"plain": (0, 0, 0), "conf": (1, 0, 0), "top": (1, 1, 0), "hr": (0, 0, 1), "guest": (0, 0, 0),
        "bot": (0, 0, 0), "botconf": (1, 0, 0), "bothr": (0, 0, 1), "stranger": (0, 0, 0)}
GROUPS = ("g_conf", "g_restr", "personnel")

def rooms(buzz):
    buzz.people = DIRECTORY
    buzz.places["g_conf"] = perm.Place("plant", "confidential")
    buzz.places["g_restr"] = perm.Place("plant", "restricted")

def add(channel, key, kind=None):
    return {"channel": channel, "pubkey": key,
            "member_kind": kind or (DIRECTORY[key].kind if key in DIRECTORY else "person")}

@pytest.mark.parametrize("key,i", [(k, i) for k in JOIN for i in range(3)])
def test_who_may_be_added_to_a_classified_group(relay, key, i):
    buzz, _, seen = relay
    rooms(buzz)
    args = add(GROUPS[i], key)
    if JOIN[key][i]:
        approved(buzz, ADDER, "add_member", "plant", args)
        assert len(seen) == 1
    else:
        with pytest.raises(perm.Refused):
            buzz.call(ADDER, "add_member", "plant", args)
        assert seen == [] and buzz.gate.pending == {}

def test_joiner_rule_holds_for_an_agent_asking_and_a_false_member_kind(relay):
    buzz, _, seen = relay
    rooms(buzz)
    asking = person(kind="agent", admin_of=PLANT, clearance="confidential")
    for p, args in ((asking, add("g_conf", "plain")), (asking, add("g_conf", "bot")),
                    (ADDER, add("g_conf", "botconf", "person")), (ADDER, add("general", "bot", "person"))):
        with pytest.raises(perm.Refused):
            buzz.call(p, "add_member", "plant", args)
    assert seen == []

def test_open_group_takes_an_unlisted_member_and_a_revoked_joiner_voids_the_approval(relay):
    buzz, _, seen = relay
    rooms(buzz)
    approved(buzz, ADDER, "add_member", "plant", add("general", "stranger"))
    with pytest.raises(Held) as h:
        buzz.call(ADDER, "add_member", "plant", add("g_conf", "conf"))
    token = buzz.gate.approve(h.value.item["id"], ADDER)
    buzz.people = dict(DIRECTORY, conf=person())
    with pytest.raises(perm.Refused):
        buzz.call(ADDER, "add_member", "plant", add("g_conf", "conf"), approval=token)
    assert len(seen) == 1

PM = dict(desktops=PLANT)
LOW = [P("o", "Owner"), P("a", "Admin", **PM), P("mo", "Member", **PM),
       P("d", "Member", admin_of=PLANT, clearance="restricted", **PM),     # a level never opens an area
       P("mo", "Member", kind="agent", owner="x", grants=PER_P, **PM)]

@pytest.mark.parametrize("asker", [who("Member", grants=PER_P), who("Member", "agent", grants=PER_P)], ids=["person", "agent"])
def test_approver_below_the_label_never_reaches_the_relay(relay, asker):
    buzz, _, seen = relay
    args = {"channel": "personnel", "text": "rota"}
    with pytest.raises(Held) as h:
        buzz.call(asker, "post", "plant", args)        # the label comes from the group alone
    item = h.value.item["id"]
    for low in LOW:
        with pytest.raises(perm.Refused):
            buzz.gate.approve(item, P(low.id if low.id != "mo" else asker.owner or asker.id, low.role, kind=low.kind,
                                      owner=low.owner, clearance=low.clearance, admin_of=low.admin_of,
                                      desktops=low.desktops, grants=low.grants))
    with pytest.raises(perm.Refused):
        buzz.call(asker, "post", "plant", args, approval="ok-" + item)
    assert seen == [] and item in buzz.gate.pending
    token = buzz.gate.approve(item, P("boss", "Owner", grants=PER_P))
    buzz.call(asker, "post", "plant", args, approval=token)
    assert len(seen) == 1
