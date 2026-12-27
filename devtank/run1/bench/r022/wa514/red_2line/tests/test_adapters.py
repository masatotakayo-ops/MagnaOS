import json, os
import os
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
    assert sent[-1] == {"kind": 9000, "tags": [["h", "c"], ["p", "k"], ["role", "bot"]], "content": "", "signer": "aurora-service"}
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
def test_a_group_with_an_agent_maps_to_a_buzz_type_that_takes_agents(ledger, owner):
    from aurora_contracts.adapters.buzz import plan_group
    ch = "3b241101-e2bb-4255-8caf-4136c566a962"
    def who(i, **k):
        k.setdefault("desktops", frozenset({"plant"}))
        return perm.Principal(i, k.pop("role", "Member"), **k), "key-" + i
    boss = (owner, "key-olga")
    bot = who("bot", kind="agent", owner="olga")
    ad, sent = make(A.Buzz, ledger)
    plan = plan_group([boss, bot], "plant", "stream", "Line 3", ch)
    for op, args in plan:
        approved(ad, owner, op, "plant", args)
    assert ["channel_type", "stream"] in sent[0]["tags"] and ["visibility", "private"] in sent[0]["tags"]
    assert sent[1]["tags"][1:] == [["p", "aurora-service"], ["role", "admin"]]
    assert sent[2]["tags"][1:] == [["p", "key-bot"], ["role", "bot"]] and sent[2]["signer"] == "aurora-service"
    # direct chats: one agent alone, or up to 9 people with the caller, stay a DM
    assert plan_group([boss, bot], "plant", "direct") == [("open_dm", {"others": ["key-bot"]})]
    people = [who("p%d" % i) for i in range(9)]
    (op, args), = plan_group([boss] + people[:8], "plant", "direct")
    approved(ad, owner, op, "plant", args)
    assert len(sent[-1]["tags"]) == 8
    # a tenth person, or an agent beside two people, becomes a private stream, never an over-full DM
    for members in ([boss] + people, [boss, people[0], bot]):
        plan = plan_group(members, "plant", "direct", channel=ch, data_class="open")
        assert plan[0][1]["type"] == "stream" and plan[0][1]["visibility"] == "private"
        assert [a["pubkey"] for o, a in plan if o == "add_member" and a["member_kind"] != "service"] == [k for _p, k in members[1:]]
    assert plan_group([boss, bot], "plant", "forum", "News", ch, "open")[0][1]["visibility"] == "open"
    for members, kw in (([boss, bot], {"shape": "group"}), ([boss], {}), ([boss, bot, bot], {}),
                        ([bot, boss], {}), ([boss, bot], {"data_class": "restricted"}),
                        ([who("mo"), bot], {}), ([boss, who("x", kind="agent", owner="")], {})):
        with pytest.raises(perm.Refused):
            plan_group(members, "plant", channel=ch, name="n", **kw)
    with pytest.raises(perm.Refused):
        ad.call(owner, "create_group", "plant", {"name": "q", "type": "stream", "visibility": "public"})
    ad.call(owner, "create_group", "plant", {"name": "q", "type": "stream"})
    assert ["visibility", "private"] in sent[-1]["tags"]

# ---- clearance of the joiner and of the approver (round 10) ----
CONF = "confidential"

def joiners(buzz):
    buzz.people = {"k-low": P("low", "Member", desktops=PLANT),
                   "k-bot": who("Member", "agent"),
                   "k-ok": P("ok", "Member", desktops=PLANT, grants=frozenset({PER}))}

@pytest.mark.parametrize("key,kind", [("k-low", "person"), ("k-bot", "agent"), ("k-nobody", "person"), ("k-ok", "agent")])
def test_an_uncleared_joiner_never_reaches_the_relay(relay, key, kind):
    buzz, _, seen = relay
    joiners(buzz)
    admin = P("u", "Admin", desktops=PLANT, grants=frozenset({PER}))
    with pytest.raises(perm.Refused):
        buzz.call(admin, "add_member", "plant", {"channel": "personnel", "pubkey": key, "member_kind": kind})
    assert seen == []

def test_a_cleared_joiner_is_added_after_a_cleared_person_approves(relay):
    buzz, _, seen = relay
    joiners(buzz)
    buzz.gate.second_person = lambda: True      # the setting on; off, the asker's own yes is taken
    admin = P("u", "Admin", desktops=PLANT, grants=frozenset({PER}))
    args = {"channel": "personnel", "pubkey": "k-ok", "member_kind": "person"}
    with pytest.raises(Held) as h:
        buzz.call(admin, "add_member", "plant", args)
    with pytest.raises(perm.Refused):      # an Owner without the area grant may not approve it
        buzz.gate.approve(h.value.item["id"], P("boss", "Owner"))
    assert seen == []
    with pytest.raises(perm.Refused, match="another admin or the owner"):
        buzz.gate.approve(h.value.item["id"], admin)          # the asker's own yes
    token = buzz.gate.approve(h.value.item["id"], P("v", "Admin", desktops=PLANT, grants=frozenset({PER})))
    buzz.call(admin, "add_member", "plant", args, approval=token)
    assert len(seen) == 1 and "ok" in buzz.places["personnel"].members

def test_an_approver_below_the_label_cannot_release_an_agents_post(relay):
    buzz, _, seen = relay
    args = {"channel": "personnel", "text": "rota"}
    with pytest.raises(Held) as h:
        buzz.call(CLEARED, "post", "plant", args, data_class=PER)
    for approver in (P("mo", "Member", desktops=PLANT), P("boss", "Owner"), P("a", "Admin", desktops=PLANT)):
        with pytest.raises(perm.Refused):
            buzz.gate.approve(h.value.item["id"], approver)
    assert seen == []

def test_a_new_groups_label_is_recorded_once_and_cannot_be_lowered(relay):
    buzz, _, seen = relay
    boss = P("u", "Owner", clearance="restricted")
    args = {"name": "plan", "type": "stream", "channel": "c-new", "label": CONF}
    with pytest.raises(perm.Refused):
        buzz.call(boss, "create_group", "plant", dict(args, visibility="open"))
    with pytest.raises(perm.Refused):
        buzz.call(P("u", "Member", desktops=PLANT), "create_group", "plant", args)
    assert seen == []
    buzz.call(boss, "create_group", "plant", args)
    assert buzz.places["c-new"].label == CONF and buzz.places["c-new"].private
    for again in (dict(args, label="open"), {"name": "x", "type": "stream", "channel": "personnel"}):
        with pytest.raises(perm.Refused):
            buzz.call(boss, "create_group", "plant", again)
    assert len(seen) == 1
# NOCA inbound. The stand-in worker replays what a real NOCA 0807956 run printed
# (tests/noca_recorded.json, made by tools/noca_live.py --record).
import json as _json
from aurora_contracts import job as _jobs
from aurora_contracts.adapters.noca import NocaBridge

with open(os.path.join(os.path.dirname(__file__), "noca_recorded.json")) as _f:
    RECORDED = _json.load(_f)

class Worker:
    """Stand-in NOCA: answers each command with the next recorded reply for it."""
    def __init__(self, replies):
        self.replies, self.argv = [dict(c) for c in replies], []
    def __call__(self, req):
        self.argv.append(req["argv"])
        op = req["argv"][1]
        i = next(i for i, c in enumerate(self.replies) if c["op"] == op)
        return self.replies.pop(i)["out"]
    def sent(self, op):
        return [a for a in self.argv if a[1] == op]

def bridge(ledger, owner, replies, g=None):
    worker = Worker(replies)
    ad = A.Noca(worker, g or Gate(), ledger)
    job = _jobs.Job("t1", owner.id, "plant", "p", ("nora",), ("noca",), 1.0, 10, ledger=ledger)
    return NocaBridge(ad, job, owner, "nora"), worker

def names(ledger):
    return [e["type"] for e in ledger.events if e["type"] != "admin.action"]

def test_noca_approval_request_holds_the_job_and_approving_resumes_it(ledger, owner, member):
    b, worker = bridge(ledger, owner, RECORDED["approve"][1:])
    items = b.pull()
    assert b.job.state == "held" and len(items) == 1
    assert names(ledger) == ["job.created", "worker.started", "worker.step", "worker.held", "decision.needed"]
    item = items[0]
    assert item["calls"][0]["tool"] == "local_file" and "APPROVED-EFFECT" in item["body"]
    assert worker.sent("respond") == [] and worker.sent("resume") == []
    viewer = perm.Principal("vi", "Viewer", desktops=frozenset({"plant"}))
    agent = perm.Principal("bot", "Member", kind="agent", owner=owner.id, desktops=frozenset({"plant"}))
    for who in (viewer, agent, member):       # member did not ask for this job
        with pytest.raises(perm.Refused):
            b.decide(item["id"], who, decision="approve")
    with pytest.raises(perm.Refused):
        b.decide(item["id"], owner, decision="always")
    assert worker.sent("respond") == [] and b.job.state == "held" and item["id"] in b.adapter.gate.pending
    b.decide(item["id"], owner, decision="approve")
    rid = item["request_id"]
    assert worker.sent("respond") == [["noca-agent", "respond", "--task-id=t1", "--request-id=" + rid, "--decision=approve"]]
    assert worker.sent("resume") == [["noca-agent", "resume", "--task-id=t1"]]
    assert names(ledger)[5:] == ["decision.done", "worker.released", "worker.done"]
    done = [e for e in ledger.events if e["type"] == "decision.done"][0]["data"]
    assert done == {"id": item["id"], "outcome": "approved", "by": owner.id}
    assert b.job.state == "verifying" and b.job.result == "Report written"     # a claim; no checker yet
    assert [s.label for s in b.job.steps] == ["Write the report file"]
    assert b.adapter.gate.pending == {} and ledger.check()

def test_noca_deny_reaches_the_worker(ledger, owner):
    b, worker = bridge(ledger, owner, RECORDED["deny"][1:])
    item = b.pull()[0]
    b.decide(item["id"], owner, decision="deny")
    assert worker.sent("respond")[0][-1] == "--decision=deny"
    assert b.job.state == "failed" and names(ledger)[-1] == "job.failed"
    assert [e["data"]["outcome"] for e in ledger.events if e["type"] == "decision.done"] == ["denied"]
    assert b.adapter.gate.pending == {}

# Cases the recorded run does not reach: hand-written replies in NOCA's envelope.
def _ok(op, data):
    return {"op": op, "out": {"ok": True, "data": data}}

def _req(rid, status="pending", calls=True):
    p = {"request_id": rid, "question": "Which release?" if not calls else "Approve or deny", "approvals": []}
    if calls:
        p["approvals"] = [{"tool": "terminal", "args": {"command": "run"}}]
    return {"id": rid, "kind": "input", "status": status, "payload": p}

def _look(status, *requests, final=None):
    return [_ok("events", {"events": []}), _ok("status", {"status": status, "requests": list(requests), "final": final})]

def test_noca_two_requests_resume_only_after_both(ledger, owner):
    b, worker = bridge(ledger, owner, _look("awaiting_input", _req("r1"), _req("r2")) + [
        _ok("respond", {}), _ok("respond", {}), _ok("resume", {})] + _look("running", _req("r1", "consumed")))
    one, two = b.pull()
    b.decide(one["id"], owner, decision="approve")
    assert worker.sent("resume") == [] and b.job.state == "held"
    b.decide(two["id"], owner, decision="approve")
    assert len(worker.sent("resume")) == 1 and b.job.state == "running"

def test_noca_question_is_answered_not_approved(ledger, owner):
    b, worker = bridge(ledger, owner, _look("awaiting_input", _req("q1", calls=False)) + [
        _ok("respond", {}), _ok("resume", {})] + _look("running"))
    item = b.pull()[0]
    for bad in ({"decision": "approve"}, {"answer": "  "}):
        with pytest.raises(perm.Refused):
            b.decide(item["id"], owner, **bad)
    b.decide(item["id"], owner, answer="the second")
    assert worker.sent("respond")[0][-1] == "--answer=the second" and len(worker.sent("resume")) == 1

def test_noca_refusal_and_failed_resume_are_not_reported_as_running(ledger, owner):
    bad = {"op": "resume", "out": {"ok": False, "error": {"code": "stale_revision"}}}
    b, _ = bridge(ledger, owner, _look("awaiting_input", _req("r1")) + [_ok("respond", {}), bad])
    item = b.pull()[0]
    with pytest.raises(perm.Refused):
        b.decide(item["id"], owner, decision="approve")
    assert b.job.state == "held" and b.adapter.gate.pending == {}

def test_noca_answer_given_outside_aurora_is_recorded(ledger, owner):
    b, _ = bridge(ledger, owner, _look("awaiting_input", _req("r1")) + _look("awaiting_input", _req("r1", "answered")))
    item = b.pull()[0]
    b.pull()
    assert b.adapter.gate.pending == {} and b.open == {}
    assert [e["data"]["outcome"] for e in ledger.events if e["type"] == "decision.done"] == ["answered outside AURORA"]
    with pytest.raises(perm.Refused):
        b.decide(item["id"], owner, decision="approve")

def test_noca_stop_cancels_and_cursor_moves(ledger, owner):
    b, worker = bridge(ledger, owner, [_ok("events", {"events": [{"seq": 7, "kind": "created", "data": {}}]}),
        _ok("status", {"status": "running", "requests": []})] + _look("stopped"))
    b.pull()
    b.pull()
    assert worker.sent("events")[1][-1] == "--after=7" and b.job.state == "cancelled"

@pytest.mark.parametrize("status", ["paused", "interrupted"])
def test_noca_paused_or_interrupted_holds_the_job_until_a_person_resumes(ledger, owner, status):
    b, worker = bridge(ledger, owner, _look("running") + _look(status) + [_ok("resume", {})] + _look("running"))
    b.job.start("nora")
    b.pull()
    b.pull()
    assert b.job.state == "held" and b.job.held_effect == "pause"
    bot = perm.Principal("bot", "Member", kind="agent", owner=owner.id, desktops=frozenset({"plant"}))
    viewer = perm.Principal("vi", "Viewer", desktops=frozenset({"plant"}))
    for who_ in (bot, viewer):
        with pytest.raises(perm.Refused):
            b.resume(who_)
    assert worker.sent("resume") == []
    b.resume(owner)
    assert len(worker.sent("resume")) == 1 and b.job.state == "running"

def test_noca_a_request_on_a_paused_worker_still_waits_for_a_person(ledger, owner):
    b, worker = bridge(ledger, owner, _look("paused") + _look("awaiting_input", _req("r1")) + _look("running", _req("r1")))
    b.pull()
    b.pull()
    b.pull()
    assert b.job.state == "held" and b.job.held_effect != "pause"
    with pytest.raises(perm.Refused):
        b.resume(owner)
    assert worker.sent("resume") == []

@pytest.mark.parametrize("path", [".claude/settings.json", ".bashrc", "a/.ssh/authorized_keys", "~/.claude/settings.json"])
def test_agentverse_refuses_engine_settings_and_other_dot_files(path, ledger, owner, tmp_path):
    ad, sent = av(ledger, tmp_path)
    with pytest.raises(perm.Refused):
        ad.call(owner, "write_file", "plant", {"name": "p", "path": path, "content": "x"})
    assert sent == []
