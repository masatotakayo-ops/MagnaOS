from pathlib import Path
def sub(f, old, new):
    p = Path(f); t = p.read_text(); assert t.count(old) == 1, (f, old, t.count(old)); p.write_text(t.replace(old, new))
S = "aurora_contracts/settings.py"
sub(S, 'BOSSES = ("Owner", "Admin")\n', 'BOSSES = ("Owner", "Admin")\nSOURCES = ("settings", "ask")  # where a person\'s change came from; history and the ledger keep it\nMINUTES = ("me.quietFrom", "me.quietTo")    # minutes after midnight\n')
sub(S, '    if key in FIXED and value != FIXED[key]:', '    if key in MINUTES and not 0 <= value <= 1439:\n        raise perm.Refused("%s is a time of day, 0 to 1439 minutes" % key)\n    if key in FIXED and value != FIXED[key]:')
sub(S, '''    def set(self, key, p, value, desktop=None):
        return self._change(key, p, value, desktop, policy=False)

    def reset(''', '''    def set(self, key, p, value, desktop=None, src="settings"):
        return self._change(key, p, value, desktop, policy=False, src=src)

    def reset(''')
sub(S, 'n = self._change(key, p, value, desktop, policy=True)', 'n = self._change(key, p, value, desktop, policy=True, src="settings")')
sub(S, '''    def _change(self, key, p, value, desktop, policy):
        s, where''', '''    def admit(self, key, p, value, desktop=None, src="settings", policy=False):
        """Every refusal a change can meet before anything is written."""
        if src not in SOURCES:
            raise perm.Refused("unknown source: %s" % src)
        s, where''')
sub(S, '''                raise perm.Refused("locked by an admin")
        was''', '''                raise perm.Refused("locked by an admin")
        return s, where, lk

    def _change(self, key, p, value, desktop, policy, src):
        s, where, lk = self.admit(key, p, value, desktop, src, policy)
        was''')
sub(S, '''        self.history.append((key, where, was, value))
        self._note(p.id, key, where, was, value, "settings")''', '''        self.history.append((key, where, was, value, src))
        self._note(p.id, key, where, was, value, src)''')
sub(S, '''    def undo(self, n, p):
        key, where, old, new = self.history[n]''', '''    def undoable(self, n, p, src="settings"):
        """Refuse now what undo(n) would refuse; else (key, old value, desktop)."""
        key, where, old, new, _src = self.history[n]''')
sub(S, '''        return self.set(key, p, old, where if CATALOG[key]["scope"] == "desktop" else None)''', '''        desk = where if CATALOG[key]["scope"] == "desktop" else None
        self.admit(key, p, old, desk, src)
        return key, old, desk

    def undo(self, n, p, src="settings"):
        key, old, desk = self.undoable(n, p, src)
        return self.set(key, p, old, desk, src=src)''')
B = "aurora_contracts/adapters/buzz.py"
sub(B, '''from .. import permissions as perm
from .base import Adapter, Op
''', '''import uuid
from .. import permissions as perm
from .base import Adapter, Op

MAX_DM_PEOPLE = 9                  # Buzz counts people including the sender; agents do not count
SERVICE = "aurora-service"         # recorded owner of every agent; owner_only, so only it adds them

def plan_group(members, desktop, shape="stream", name="", channel="", data_class="internal", now=0.0):
    """Map one AURORA group or chat to the Buzz calls that make it. members: (Principal, pubkey)
    pairs, the caller first. Returns [(operation, args)]; raises Refused before anything is sent."""
    if shape not in ("stream", "forum", "direct"):
        raise perm.Refused("an AURORA group is a stream, a forum, or a direct chat")
    keys = [k for _p, k in members]
    if len(members) < 2 or len(set(keys)) != len(keys) or members[0][0].kind != "person":
        raise perm.Refused("a group is a person plus at least one other, each listed once")
    for p, _k in members:
        perm.check(p, "read", desktop, data_class=data_class, now=now)
    agents = sum(p.kind == "agent" for p, _k in members)
    # A DM takes at most 9 people, and Buzz refuses an owner_only agent in a DM of three or more
    # that anyone but its owner opens. Either case becomes a private stream instead.
    if shape == "direct":
        if len(members) - agents <= MAX_DM_PEOPLE and (not agents or len(members) == 2):
            return [("open_dm", {"others": keys[1:]})]
        shape = "stream"
        data_class = max(data_class, "internal", key=perm.rank)
    caller = members[0][0]
    perm.check(caller, "access", desktop, data_class=data_class, now=now)  # no half-made group
    uuid.UUID(channel)
    plan = [("create_group", {"name": name or "chat", "type": shape, "channel": channel,
                              "visibility": "open" if data_class == "open" else "private"})]
    if agents:
        plan.append(("add_member", {"channel": channel, "pubkey": SERVICE, "member_kind": "service"}))
    plan += [("add_member", {"channel": channel, "pubkey": k, "member_kind": p.kind}) for p, k in members[1:]]
    return plan
''')
sub(B, 'Op("create_group", "write", "buzz.create_group", "Start a group", ("name", "type")),', 'Op("create_group", "write", "buzz.create_group", "Start a group", ("name", "type"), ("channel", "visibility")),')
sub(B, 'if op.name == "open_dm" and not', 'if op.name == "create_group" and args.get("visibility", "private") not in ("open", "private"):\n            raise perm.Refused("a group is open or private")\n        if op.name == "open_dm" and not')
sub(B, 'args["member_kind"] not in ("person", "agent"):', 'args["member_kind"] not in ("person", "agent", "service"):')
sub(B, 'raise perm.Refused("member is a person or an agent")', 'raise perm.Refused("member is a person, an agent, or the AURORA service")')
# Buzz makes a channel open unless told otherwise, so private is the default here
sub(B, '["channel_type", args["type"]]]', '["channel_type", args["type"]], ["visibility", args.get("visibility", "private")]]')
sub(B, '["role", "bot" if args["member_kind"] == "agent" else "member"]]', '["role", {"agent": "bot", "service": "admin"}.get(args["member_kind"], "member")]]')
sub(B, '        return {"kind": self.KINDS[op.name], "tags": tags, "content": content}', '''        event = {"kind": self.KINDS[op.name], "tags": tags, "content": content}
        if op.name == "add_member" and args["member_kind"] == "agent":
            event["signer"] = SERVICE        # a person's signature is refused for an owner_only agent
        return event''')
sub("tests/test_adapters.py", '["role", "bot"]], "content": ""}', '["role", "bot"]], "content": "", "signer": "aurora-service"}')
Path("aurora_contracts/ask.py").write_text('''"""Ask as a source of setting changes: plain words become a closed list of (key, value), which the
settings contract admits or refuses like any other change. In production a model may produce the
list; this grammar is the floor that runs without one. Not understood means nothing changes."""
import re
from . import permissions as perm
from .settings import CATALOG

_TIME = re.compile(r"^(\\d{1,2})(?::(\\d\\d))? ?(am|pm)?$")
_QUIET = re.compile(r"^(?:turn|switch) (?:(on|off) quiet hours|quiet hours (on|off))"
                    r"(?: (?:at|from) (.+?))?(?: (?:to|until) (.+))?$")
_FLAG = re.compile(r"^(?:turn|switch) (on|off) (.+)$")

def minutes(text):
    """"10 pm", "10:30pm", or "22:00". A bare "10" is ambiguous and refused."""
    m = _TIME.match(text)
    if not m or not (m[2] or m[3]):
        raise perm.Refused("say the time as 10 pm or 22:00")
    h, mins, half = int(m[1]), int(m[2] or 0), m[3]
    if mins > 59 or h > (12 if half else 23) or (half and h < 1):
        raise perm.Refused("not a time of day: %s" % text)
    if half:
        h = h % 12 + (12 if half == "pm" else 0)
    return h * 60 + mins

def intent(text):
    t = " ".join(text.lower().split()).rstrip(".!")
    t = t.removeprefix("please ").removesuffix(" please")
    m = _QUIET.match(t)
    if m:
        on = (m[1] or m[2]) == "on"
        if not on and (m[3] or m[4]):
            raise perm.Refused("say either off, or on with times")
        times = [(k, minutes(v)) for k, v in (("me.quietFrom", m[3]), ("me.quietTo", m[4])) if v]
        return times + [("me.quiet", on)]
    m = _FLAG.match(t)
    keys = [k for k, s in CATALOG.items() if m and s["type"] == "bool" and s["label"].lower() == m[2]]
    if len(keys) == 1:
        return [(keys[0], m[1] == "on")]
    raise perm.Refused("I did not understand which setting to change")

class Ask:
    def __init__(self, settings):
        self.settings, self.done = settings, {}      # person id -> stack of history numbers

    def request(self, text, p, desktop=None):
        """Apply a request for the signed-in person who typed it; all of it or none."""
        changes = intent(text)
        for key, value in changes:
            self.settings.admit(key, p, value, desktop, "ask")
        made = []
        try:
            for key, value in changes:
                made.append(self.settings.set(key, p, value, desktop, src="ask"))
        except Exception:
            for n in reversed(made):
                self.settings.undo(n, p, src="ask")
            raise
        self.done.setdefault(p.id, []).append(made)
        return made

    def undo(self, p):
        """Take back this person's last request; refused whole if any part changed since."""
        if p is None or not p.authenticated or not self.done.get(p.id):
            raise perm.Refused("nothing to undo")
        made = self.done[p.id][-1]
        for n in made:
            self.settings.undoable(n, p, "ask")
        for n in reversed(made):
            self.settings.undo(n, p, src="ask")
        self.done[p.id].pop()
''')
sub("check.py", 'TESTS = dict({"job": "job",', 'TESTS = dict({"ask": "ask", "job": "job",')
Path("tests/test_ask.py").write_text('''import pytest
from aurora_contracts import permissions as perm
from aurora_contracts.ask import Ask, intent
from aurora_contracts.settings import OWNERS, Settings

def make(ledger, **kw):
    s = Settings(ledger, {}, personal=True, **kw)
    return s, Ask(s)

def changed(ledger):
    return [(e["data"]["key"], e["data"]["from"], e["data"]["to"], e["data"]["src"])
            for e in ledger.events if e["type"] == "setting.changed"]

def test_ask_turns_on_quiet_hours_at_10_pm_then_undoes_it(ledger, member):
    s, ask = make(ledger)
    s.set("me.quietFrom", member, 1200)
    made = ask.request("Turn on quiet hours at 10 pm.", member)
    assert s.get("me.quiet", member) is True and s.get("me.quietFrom", member) == 1320
    assert [s.history[n][4] for n in made] == ["ask", "ask"] and s.history[0][4] == "settings"
    assert changed(ledger)[1:] == [("me.quietFrom", 1200, 1320, "ask"), ("me.quiet", False, True, "ask")]
    ask.undo(member)
    assert s.get("me.quiet", member) is False and s.get("me.quietFrom", member) == 1200
    assert [c[3] for c in changed(ledger)[3:]] == ["ask", "ask"]
    with pytest.raises(perm.Refused):
        ask.undo(member)

def test_words_it_reads():
    assert intent("please turn quiet hours on from 22:30 until 7 am") == [
        ("me.quietFrom", 1350), ("me.quietTo", 420), ("me.quiet", True)]
    assert intent("turn on quiet hours at 12 am")[0] == ("me.quietFrom", 0)
    assert intent("switch off quiet hours") == [("me.quiet", False)]
    assert intent("turn off sound effects") == [("me.sound", False)]

@pytest.mark.parametrize("text", [
    "turn on quiet hours at 10", "turn on quiet hours at 25:00", "turn on quiet hours at 13 pm",
    "turn off quiet hours at 10 pm", "turn off cloud models", "do not turn on quiet hours",
    "turn on quiet hours at 10 pm and delete my files", "turn off five-question safety gate"])
def test_unclear_or_forbidden_requests_change_nothing(text, ledger, owner):
    s, ask = make(ledger)
    with pytest.raises(perm.Refused):
        ask.request(text, owner)
    assert not s.values and not ledger.events

def test_all_or_nothing(ledger, owner, member):
    s, ask = make(ledger)
    s.lock("me.quiet", owner, False)
    before = len(ledger.events)
    with pytest.raises(perm.Refused):
        ask.request("turn on quiet hours at 10 pm", member)
    assert not s.values.get(("me.quietFrom", "mo")) and len(ledger.events) == before
    s.unlock("me.quiet", owner)
    ask.request("turn on quiet hours at 10 pm", member)
    s.set("me.quietFrom", member, 60)                  # changed later, on the Settings screen
    with pytest.raises(perm.Refused):
        ask.undo(member)
    assert s.get("me.quiet", member) is True

def test_a_write_that_fails_midway_is_rolled_back(ledger, member):
    s, ask = make(ledger)
    def save(state):
        if any(k == "me.quiet" and v for k, _w, v in state["values"]):
            s.values[("me.quiet", "mo")] = False
            raise OSError("disk full")
    s.save = save
    with pytest.raises(OSError):
        ask.request("turn on quiet hours at 10 pm", member)
    assert s.get("me.quietFrom", member) == 1320 - 0 and not ask.done

def test_only_a_signed_in_person(ledger):
    s, ask = make(ledger)
    bot = perm.Principal("bot", "Member", kind="agent", owner="mo")
    for who in (bot, None):
        with pytest.raises(perm.Refused):
            ask.request("turn on quiet hours", who)
    s.set("me.sound", perm.Principal("mo", "Member"), False)
    with pytest.raises(perm.Refused):
        s.set("me.sound", perm.Principal("mo", "Member"), True, src="evolve")
    for bad in (-1, 1440):
        with pytest.raises(perm.Refused):
            s.set("me.quietFrom", perm.Principal("mo", "Member"), bad)
    assert not ledger.events[1:]
''')
p = Path("tests/test_adapters.py")
p.write_text(p.read_text() + '''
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
''')
p = Path("breaks.py")
t = p.read_text().rstrip()
assert t.endswith("]")
new = [
 ('ask','aurora_contracts/ask.py','self.settings.admit(key, p, value, desktop, "ask")','pass'),
 ('ask','aurora_contracts/ask.py','made.append(self.settings.set(key, p, value, desktop, src="ask"))','made.append(self.settings.set(key, p, value, desktop))'),
 ('ask','aurora_contracts/ask.py','self.settings.undo(n, p, src="ask")\n            raise','pass\n            raise'),
 ('ask','aurora_contracts/ask.py','self.settings.undoable(n, p, "ask")','pass'),
 ('ask','aurora_contracts/ask.py','if not m or not (m[2] or m[3]):','if not m:'),
 ('ask','aurora_contracts/ask.py','if not on and (m[3] or m[4]):','if False:'),
 ('ask','aurora_contracts/ask.py','if len(keys) == 1:','if keys:'),
 ('settings','aurora_contracts/settings.py','if src not in SOURCES:','if False:'),
 ('settings','aurora_contracts/settings.py','if key in MINUTES and not 0 <= value <= 1439:','if False:'),
 ('adapters/buzz','aurora_contracts/adapters/buzz.py','<= MAX_DM_PEOPLE and','<= MAX_DM_PEOPLE + 1 and'),
 ('adapters/buzz','aurora_contracts/adapters/buzz.py','(not agents or len(members) == 2)','True'),
 ('adapters/buzz','aurora_contracts/adapters/buzz.py','perm.check(caller, "access", desktop, data_class=data_class, now=now)','pass'),
 ('adapters/buzz','aurora_contracts/adapters/buzz.py','perm.check(p, "read", desktop, data_class=data_class, now=now)','pass'),
 ('adapters/buzz','aurora_contracts/adapters/buzz.py','"open" if data_class == "open" else "private"','"open"'),
 ('adapters/buzz','aurora_contracts/adapters/buzz.py','["visibility", args.get("visibility", "private")]','["visibility", "open"]'),
 ('adapters/buzz','aurora_contracts/adapters/buzz.py','event["signer"] = SERVICE','pass'),
]
p.write_text(t[:-1] + "".join(" %r,\n" % (b,) for b in new) + "]\n")
