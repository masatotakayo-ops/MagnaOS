"""People, Groups, and Agents on Buzz, and Meetings on LiveKit, for one desktop's engine.

1. Groups, members, roles, and messages are read from the Buzz relay, signed in as the person, so Buzz's
   own membership decides what they see. Nothing here is kept as a second copy.
2. A message is shown as verified only when its id matches its bytes AND its BIP-340 signature checks.
   Who wrote it comes from the key AURORA derives for that id, never from what a message claims.
3. Every effect meets the gate. A group, a new member, and an agent's post wait in Decide. A person's own
   typed message is their own yes for exactly those bytes.
4. A meeting is a LiveKit room. An agent is in it only when LiveKit says so (meeting.py writes the Ledger).
   Inviting records the request; the agent's media client is a separate runner (deploy/agent_runner.py)."""
import functools, hashlib, json, os, re, time, urllib.request
from aurora_contracts import gate as gates, permissions as perm
from aurora_contracts.adapters.buzz import SERVICE, plan_group
from . import answer, desktops, meeting, model, restore
from .core import channel_of, operation
from .ledger import encode

AGENTS = ("yield-analyst", "checker", "aurora-ask")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9 _-]{0,49}")

# ---- BIP-340 verification (public inputs only, so timing does not matter)
def _lift(x):
    from .buzz_live import P
    if x >= P:
        return None
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    if y * y % P != y2:
        return None
    return x, y if y % 2 == 0 else P - y

def schnorr_ok(pubkey, msg, sig):
    from .buzz_live import G, N, P, _add, _mul, _tagged
    if len(pubkey) != 32 or len(sig) != 64:
        return False
    pt, r, s = _lift(int.from_bytes(pubkey, "big")), int.from_bytes(sig[:32], "big"), int.from_bytes(sig[32:], "big")
    if pt is None or r >= P or s >= N:
        return False
    e = int.from_bytes(_tagged("BIP0340/challenge", sig[:32] + pubkey + msg), "big") % N
    out = _add(_mul(G, s), _mul(pt, N - e))
    return out is not None and out[1] % 2 == 0 and out[0] == r

@functools.lru_cache(maxsize=4000)
def _sig_ok(pub, eid, sig):
    return schnorr_ok(bytes.fromhex(pub), bytes.fromhex(eid), bytes.fromhex(sig))

def verified(e):
    try:
        body = json.dumps([0, e["pubkey"], e["created_at"], e["kind"], e["tags"], e["content"]],
                          separators=(",", ":"), ensure_ascii=False).encode()
        return hashlib.sha256(body).hexdigest() == e["id"] and _sig_ok(e["pubkey"], e["id"], e["sig"])
    except (KeyError, TypeError, ValueError):
        return False

# ---- reading Buzz
def _query(app, who, filters):
    if not hasattr(app.buzz_mock, "post"):
        raise ConnectionError("this server has no Buzz relay")
    code, out = app.buzz_mock.post("/query", filters, who)
    if code != 200:
        raise ConnectionError("Buzz query refused: %s %s" % (code, out))
    return out

def _tags(e, name):
    return [t for t in e["tags"] if t and t[0] == name]

def label(who):
    return " ".join(w.capitalize() for w in who.replace("_", "-").split("-"))

def keys(app, p):
    """pubkey -> (id, kind), for every id AURORA has on record for this desktop."""
    ids = {p.id} | {e["actor"] for e in app.ledger.events} | set(AGENTS) | set(getattr(app, "roster", dict)())
    if app.story.get("person") and not getattr(app, "roster", dict)():
        ids.add(app.story["person"]["id"])
    out = {}
    for who in sorted(ids - {"aurora"}):
        out[app.buzz_mock.pubkey(who)] = (who, "agent" if who in AGENTS else "person")
    out[app.buzz_mock.pubkey(SERVICE)] = (SERVICE, "service")
    return out

def groups(app, p):
    """The groups Buzz lets this person see: name, privacy, type, and members with their roles."""
    known = keys(app, p)
    events = _query(app, p.id, [{"kinds": [39000]}, {"kinds": [39002]}])
    meta, rosters = {}, {}
    for e in sorted(events, key=lambda e: e["created_at"]):
        d = (_tags(e, "d") or [[None, None]])[0][1]
        (meta if e["kind"] == 39000 else rosters)[d] = e
    out = []
    for d, m in meta.items():
        name = (_tags(m, "name") or [["", ""]])[0][1]
        slug = channel_of(name)
        if app.buzz_mock.channel(slug) != d:        # a group of another desktop
            continue
        members = []
        for t in _tags(rosters.get(d, {"tags": []}), "p"):
            who, kind = known.get(t[1], (None, "agent" if t[-1] == "bot" else "person"))
            if kind != "service":
                members.append({"id": who, "name": label(who) if who else "Unknown key " + t[1][:8],
                                "kind": kind, "role": t[-1], "pubkey": t[1]})
        out.append({"slug": slug, "name": name, "channel": d, "private": bool(_tags(m, "private")),
                    "type": (_tags(m, "t") or [["", "stream"]])[0][1],
                    "members": sorted(members, key=lambda x: (x["kind"], x["name"]))})
    return sorted(out, key=lambda g: g["name"]), known

def messages(app, p, group, known):
    events = _query(app, p.id, [{"#h": [group["channel"]], "kinds": [9], "limit": 100}])
    out = []
    for e in sorted(events, key=lambda e: (e["created_at"], e["id"])):
        who, kind = known.get(e["pubkey"], (None, "unknown"))
        out.append({"id": e["id"], "from": who, "name": label(who) if who else "Unknown key " + e["pubkey"][:8],
                    "kind": kind, "pubkey": e["pubkey"], "text": e["content"], "at": e["created_at"],
                    "verified": verified(e)})
    return out

def on_record(app, p, found):
    """People who may be put into a group: members of this desktop's groups and its named person. Not every
    name in the Ledger: a refused outsider is in there too."""
    ids = {m["id"] for g in found for m in g["members"] if m["id"] and m["kind"] == "person"}
    if getattr(app, "roster", dict)():
        ids.update(desktops.on_desktop(app, app.story["desktop"]))
    elif app.story.get("person"):
        ids.add(app.story["person"]["id"])
    return ids - {p.id}

def view(app, p, desktop, slug=None):
    perm.check(p, "read", desktop, data_class="internal")
    found, known = groups(app, p)
    chosen = next((g for g in found if g["slug"] == slug), found[0] if found else None)
    people = {p.id: {"id": p.id, "name": label(p.id), "groups": []}}
    agents = {a: {"id": a, "name": label(a), "groups": []} for a in AGENTS}
    for g in found:
        for m in g["members"]:
            if m["id"]:
                row = (agents if m["kind"] == "agent" else people).setdefault(
                    m["id"], {"id": m["id"], "name": m["name"], "groups": []})
                row["groups"].append(g["name"])
    choose = sorted(on_record(app, p, found))
    return {"desktop": desktop, "me": p.id, "groups": found, "group": chosen and chosen["slug"],
            "messages": messages(app, p, chosen, known) if chosen else [],
            "people": list(people.values()), "agents": list(agents.values()),
            "choose": [{"id": w, "name": label(w)} for w in choose]}

def _member(app, p, desktop, slug):
    """The group as Buzz shows it to this person; it becomes the place the gate judges."""
    found, known = groups(app, p)
    g = next((g for g in found if g["slug"] == slug), None)
    if g is None or not any(m["id"] == p.id for m in g["members"]):
        raise perm.Refused("you are not in that group")
    app.places[slug] = perm.Place(desktop, "internal", True, frozenset(m["id"] for m in g["members"] if m["id"]))
    return g

# ---- a person's own message
@operation
def say_in(app, p, desktop, slug, text):
    perm.signed_in(p)
    if p.kind != "person":
        raise perm.Refused("only a person types here")
    if not isinstance(text, str) or not 0 < len(text.strip()) <= 4000:
        raise perm.Refused("a message has 1 to 4000 characters")
    g = _member(app, p, desktop, slug)
    adapter, args = app.buzz(p), {"channel": slug, "text": text.strip()}
    try:
        adapter.call(p, "post", desktop, args, data_class="internal")
    except gates.Held as h:                       # their typing it is their yes, for these bytes only
        token = app.gate.approve(h.item["id"], p)
        adapter.call(p, "post", desktop, args, approval=token, data_class="internal")
    app.ledger.emit("message.post", p.id, desktop, data={"group": g["name"]})
    return g

# ---- an agent's post: a job drafts it, a person says yes, AURORA signs it with the agent's key
@operation
def propose_post(app, p, desktop, slug, text, at=None):
    g = _member(app, p, desktop, slug)
    agent = app.agent_for(p)
    args = {"channel": slug, "text": text}
    try:
        app.buzz(agent).call(agent, "post", desktop, args, data_class="internal")
    except gates.Held as h:
        app._show(h.item, None, "%s asks to post in %s" % (label(agent.id), g["name"]), "send",
                  {"do": "team_post", "slug": slug, "name": g["name"], "text": text, "by": encode(p),
                   "at": at or int(time.time())}, body=text)
        return h.item["id"]
    raise perm.Refused("the gate did not hold a send")

def ask_agent(app, lock, anchor, p, desktop, slug, question):
    """The answer is a job (budget, Ledger, Work); its text is only a draft for the group."""
    job, said = answer.ask(app, lock, anchor, question, p, desktop, model.Model())
    with lock:
        return job.id, propose_post(app, p, desktop, slug, said[:4000])

# ---- groups and members: access changes, held for an admin
@operation
def new_group(app, p, desktop, name, people, agents):
    if not isinstance(name, str) or not NAME.fullmatch(name.strip()):
        raise perm.Refused("a group name is 1 to 50 letters, digits, spaces, hyphens, or underscores")
    name = name.strip()
    slug = channel_of(name)
    found, _known = groups(app, p)
    if any(g["slug"] == slug for g in found):
        raise perm.Refused("a group with that name exists")
    if not set(people) - {p.id} <= on_record(app, p, found) or not set(agents) <= set(AGENTS):
        raise perm.Refused("that person or agent is not on record here")
    members = [(p, p.id)]
    members += [(perm.Principal(w, "Member", desktops=frozenset({desktop})), w) for w in sorted(set(people) - {p.id})]
    members += [(perm.Principal(a, "Member", kind="agent", owner=p.id, desktops=frozenset({desktop})), a)
                for a in sorted(set(agents))]
    plan = plan_group(members, desktop, name=name, channel=app.buzz_mock.channel(slug))
    for _who, key in members:
        app.buzz_mock.pubkey(key)
    return app._hold_admin(p, "buzz.team_group", desktop,
                           {"slug": slug, "plan": json.loads(json.dumps(plan))},
                           "Make the private group %s in Buzz with %d members" % (name, len(members)),
                           {"do": "team_group", "name": name})

@operation
def new_member(app, p, desktop, slug, agent):
    g = _member(app, p, desktop, slug)
    if agent not in AGENTS or any(m["id"] == agent for m in g["members"]):
        raise perm.Refused("that agent cannot be added")
    return app._hold_admin(p, "buzz.team_member", desktop, {"slug": slug, "agent": agent},
                           "Add %s to the group %s" % (label(agent), g["name"]),
                           {"do": "team_member", "name": g["name"]})

def run(app, x, key):
    """core._run for a held team effect: spend the one yes on exactly these bytes, then do it."""
    spec, desktop = x["spec"], x["desktop"]
    p = restore.who(spec["by"])
    if spec["do"] == "team_post":
        agent, slug = app.agent_for(p), spec["slug"]
        args = {"channel": slug, "text": spec["text"]}
        try:
            g = _member(app, p, desktop, slug)
            if not any(m["id"] == agent.id for m in g["members"]):
                raise perm.Refused("%s is not in the group %s" % (label(agent.id), g["name"]))
            key_of = app.buzz_mock.pubkey(agent.id)
            there = any(e["pubkey"] == key_of and e["content"] == spec["text"] and e["created_at"] >= spec["at"]
                        for e in _query(app, p.id, [{"#h": [g["channel"]], "kinds": [9], "limit": 100}]))
            if not there:                          # a send that landed before a restart is not sent twice
                app._regrant(x)
                app.buzz(agent).call(agent, "post", desktop, args, approval=x["token"], data_class="internal")
        except OSError:
            app.gate._approved.pop(x["token"], None)
            del app.doing[key]
            propose_post(app, p, desktop, slug, spec["text"], spec["at"])   # held again: the yes is spent
            raise
        app.ledger.emit("message.post", agent.id, desktop, data={"group": spec["name"]})
        return
    args = spec["args"]
    app._regrant(x)
    app.gate.pass_through(p, spec["op"], args, "access", desktop, approval=x["token"])
    adapter, slug = app.buzz(p), args["slug"]
    if spec["do"] == "team_group":
        steps = args["plan"]
    else:
        steps = [("add_member", {"channel": slug, "pubkey": SERVICE, "member_kind": "service"}),
                 ("add_member", {"channel": slug, "pubkey": args["agent"], "member_kind": "agent"})]
        app.buzz_mock.pubkey(args["agent"])
    send = app.buzz_mock.as_signer(p.id)
    for i, (op, a) in enumerate(steps):
        a = dict(a, channel=slug)
        adapter.validate(adapter.by_name[op], a)
        try:
            send(adapter.build(adapter.by_name[op], a))
        except OSError:
            if spec["do"] == "team_member" and i == 0:    # the group may already have its service
                continue
            app.ledger.emit("admin.action", p.id, desktop, data={"cat": "buzz", "act": op + " failed", "obj": slug})
            del app.doing[key]                            # a half made group is never finished on a guess
            raise
        app.ledger.emit("admin.action", p.id, desktop, data={"cat": "buzz", "act": op, "obj": slug})
    if spec["do"] == "team_group":
        app.ledger.emit("group.created", x["by"]["id"], desktop, data={"name": spec["name"]})

# ---- meetings on LiveKit
def _livekit(method, grant, body):
    key, _, secret = os.environ["LIVEKIT_KEYS"].partition(":")
    now = int(time.time())
    tok = meeting.token(key.strip(), secret.strip(), {"nbf": now - 5, "exp": now + 60, "video": grant})
    req = urllib.request.Request(os.environ.get("AURORA_LIVEKIT_URL", "http://livekit:7880") +
                                 "/twirp/livekit.RoomService/" + method, json.dumps(body).encode(),
                                 {"Content-Type": "application/json", "Authorization": "Bearer " + tok})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.load(r)

def meetings(app, p, desktop):
    """Rooms and who is in them from LiveKit; who joined and who was asked from the Ledger."""
    perm.check(p, "read", desktop, data_class="internal")
    open_rooms = [r["name"] for r in _livekit("ListRooms", {"roomList": True}, {}).get("rooms", [])
                  if r["name"].startswith(desktop + "-")]
    log = [e for e in app.ledger.events if e["type"] in ("meeting.join", "admin.action") and e["desktop"] == desktop
           and (e["type"] == "meeting.join" or e["data"].get("cat") == "meeting")]
    rooms = {}
    for e in log:
        rid = e["data"]["id"] if e["type"] == "meeting.join" else e["data"]["obj"]
        room = rooms.setdefault(rid, {"room": rid, "joins": [], "invited": [], "pending": [], "here": [], "live": False})
        if e["type"] == "meeting.join":
            room["joins"].append({"id": e["actor"], "name": label(e["actor"]), "at": e["ts"], "seq": e["seq"]})
            room["pending"] = [a for a in room["pending"] if a != e["actor"]]
        elif e["data"]["act"] == "agent invited":
            agent = app.agent_for(p).id
            room["invited"].append({"id": agent, "by": e["actor"], "seq": e["seq"]})
            room["pending"] = [agent]
    for rid in open_rooms:
        room = rooms.setdefault(rid, {"room": rid, "joins": [], "invited": [], "pending": [], "here": [], "live": True})
        room["live"] = True
        for who in _livekit("ListParticipants", {"roomAdmin": True, "room": rid}, {"room": rid}).get("participants", []):
            part = who["identity"].split(":", 2)
            room["here"].append({"identity": who["identity"], "name": label(part[-1])})
    return {"desktop": desktop, "rooms": sorted(rooms.values(), key=lambda r: (not r["live"], r["room"]))}

@operation
def start_meeting(app, p, desktop, name):
    if not isinstance(name, str) or not NAME.fullmatch(name.strip()):
        raise perm.Refused("a meeting name is 1 to 50 letters, digits, spaces, hyphens, or underscores")
    room = "%s-%s" % (desktop, channel_of(name.strip()))
    app.gate.pass_through(p, "livekit.create_room", {"room": room}, "write", desktop, data_class="internal")
    _livekit("CreateRoom", {"roomCreate": True}, {"name": room, "empty_timeout": 1800})
    app.ledger.emit("admin.action", p.id, desktop, data={"cat": "meeting", "act": "started", "obj": room})
    return room

@operation
def invite(app, p, desktop, room):
    if not isinstance(room, str) or not room.startswith(desktop + "-"):
        raise perm.Refused("that room is on another desktop")
    if not any(r["name"] == room for r in _livekit("ListRooms", {"roomList": True}, {}).get("rooms", [])):
        raise perm.Refused("that meeting is not running")
    app.gate.pass_through(p, "livekit.invite_agent", {"room": room}, "write", desktop, data_class="internal")
    app.ledger.emit("admin.action", p.id, desktop, data={"cat": "meeting", "act": "agent invited", "obj": room})

# ---- the doors
def get(app, lock, p, desktop, path, query):
    if path == "/team":
        return view(app, p, desktop, query.get("group", [None])[0])
    with lock:
        return meetings(app, p, desktop)

def post(app, lock, anchor, p, desktop, path, a):
    if path == "/team/post":
        with lock:
            g = say_in(app, p, desktop, a["group"], a["text"])
        asked = next((m for m in g["members"] if m["id"] == app.agent_for(p).id
                      and re.search("@" + re.escape(m["name"]) + r"\b", a["text"], re.I)), None)
        if not asked:
            return {"said": "Sent to " + g["name"]}
        job, item = ask_agent(app, lock, anchor, p, desktop, a["group"], a["text"].strip())
        return {"said": "%s drafted an answer in job %s. It waits in Decide as %s." % (asked["name"], job, item),
                "job": job, "held": item}
    with lock:
        if path == "/team/group":
            return {"held": new_group(app, p, desktop, a["name"], a.get("people", []),
                                      a.get("agents", ["yield-analyst"]))}
        if path == "/team/member":
            return {"held": new_member(app, p, desktop, a["group"], a["agent"])}
        if path == "/meeting/start":
            return {"room": start_meeting(app, p, desktop, a["name"])}
        if path == "/meeting/invite":
            invite(app, p, desktop, a["room"])
            return {"said": "Asked the agent to join"}
    raise perm.Refused("no such path")
