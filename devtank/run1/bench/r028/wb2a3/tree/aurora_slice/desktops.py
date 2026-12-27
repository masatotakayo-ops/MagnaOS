"""Desktops are a list, not names in the code. A group desktop exists because a verified token names it
(a realm group); it gets its own engine, signed Ledger, and Decide on first use. Every person who may
change things also has one personal desktop, and is its Admin. Nothing else can reach that one."""
import dataclasses, glob, hashlib, json, os, re, threading
from aurora_contracts import permissions as perm
from aurora_contracts.adapters.buzz import plan_group
from . import core

# No hyphen: a meeting room is named "<desktop>-<anything>", so "plant" must not be able to
# open the room of a desktop called "plant-night".
GROUP = re.compile(r"[a-z0-9][a-z0-9_]{0,39}")
MINE = "personal"          # the name a person says for their own desktop
OWN = perm.PERSONAL        # the prefix of its key; no realm group may use it
DEFAULT = "story_default.json"

def reserved(name):
    return name == MINE or name.startswith(OWN)

def group_desktops(p):
    """The desktops a person's realm groups name. A name AURORA cannot keep apart is not a desktop."""
    return sorted(d for d in p.desktops if GROUP.fullmatch(d) and not reserved(d))

def personal_key(p):
    """One per person, or None: a Guest, a Viewer, and an agent have none."""
    if p.kind != "person" or p.role not in ("Owner", "Admin", "Member"):
        return None
    return OWN + hashlib.sha256(p.id.encode()).hexdigest()[:24]

def resolve(p, asked, known=()):
    """(the caller as seen on that desktop, its key). Refused unless this caller may be there.
    known: desktops already open, which an Owner may enter without being in the group."""
    if p.kind != "person":
        raise perm.Refused("people only")
    groups, own = group_desktops(p), personal_key(p)
    p = dataclasses.replace(p, desktops=frozenset(groups),
                            admin_of=frozenset(d for d in p.admin_of if d in groups or (d in known and not reserved(d))))
    if asked is None:
        asked = groups[0] if groups else MINE
    if asked == MINE or (own and asked == own):
        if not own:
            raise perm.Refused("this role has no personal desktop")
        return dataclasses.replace(p, desktops=p.desktops | {own}, admin_of=p.admin_of | {own}), own
    if reserved(asked):
        raise perm.Refused("that is another person's desktop")        # an Owner too
    if asked not in groups and not (asked in known and (p.role == "Owner" or asked in p.admin_of)):
        raise perm.Refused("no such desktop")
    perm.check(p, "read", asked, data_class="internal")
    return p, asked

def story_for(desktop, config=core.CONFIG):
    """A desktop's own story file if the configuration has one, else the default one with its name."""
    for path in sorted(glob.glob(os.path.join(config, "story*.json"))):
        if os.path.basename(path) != DEFAULT:
            s = core.load_story(path)
            if s["desktop"] == desktop:
                return s
    with open(os.path.join(config, DEFAULT)) as f:
        text = f.read()
    title = "My" if desktop.startswith(OWN) else desktop.replace("_", " ").capitalize()
    s = json.loads(text.replace("{desktop}", desktop).replace("{Title}", title))
    s["folder"] = config
    return s

class Desktops:
    def __init__(self, data, make=core.Slice, config=core.CONFIG):
        self.data, self.make, self.config = data, make, config
        self.apps, self.locks, self._new = {}, {}, threading.Lock()

    def saved(self):
        """Desktops that have a Ledger on disk, so a restart finds held jobs again."""
        if not os.path.isdir(self.data):
            return []
        return sorted(d for d in os.listdir(self.data) if (GROUP.fullmatch(d) or d.startswith(OWN))
                      and os.path.exists(os.path.join(self.data, d, "ledger.jsonl")))

    def get(self, desktop):
        """(engine, lock). Made once, also when two callers ask at the same moment."""
        with self._new:
            if desktop not in self.apps:
                app = self.make(desktop, story_for(desktop, self.config), os.path.join(self.data, desktop))
                self.locks[desktop] = threading.RLock()
                self.apps[desktop] = app
            return self.apps[desktop], self.locks[desktop]

def on_desktop(app, desktop, roles=("Owner", "Admin", "Member")):
    """The wizard's people of this desktop. Empty on a workspace no wizard built."""
    return sorted(u for u, r in getattr(app, "roster", dict)().items() if desktop in r["desktops"] and r["role"] in roles)

def set_up_group(app, admin):
    """Hold the desktop's Buzz group in Decide, in the name of an admin of this desktop: a private
    stream, that admin, the story's person if there is one, the agent as bot, and the checker.
    Returns the Decide item id, or None when there is nothing to ask."""
    desktop = app.story["desktop"]
    if any((s or {}).get("do") == "group" for s in app.then.values()):
        return None                                   # already waiting for a yes
    perm.check(admin, "access", desktop)
    person = app.story.get("person")
    members = [(admin, admin.id)]
    # a wizard-built workspace has its own people; the story's sample person is nobody there
    others = on_desktop(app, desktop) if getattr(app, "roster", dict)() else [person["id"]] if person else []
    members += [(perm.Principal(u, "Member", desktops=frozenset({desktop})), u) for u in others if u != admin.id]
    agent = app.agent_for(admin)
    members.append((agent, agent.id))
    cid = app.buzz_mock.channel(app.channel) if hasattr(app.buzz_mock, "channel") else "0" * 8 + "-0000" * 3 + "-" + "0" * 12
    plan = plan_group(members, desktop, name=app.story["group"], channel=cid)
    plan.append(("add_member", {"channel": cid, "pubkey": "checker", "member_kind": "agent"}))
    if hasattr(app.buzz_mock, "pubkey"):
        app.buzz_mock.pubkey("checker")
    return app.set_up_group(admin, cid, plan)         # nothing reaches Buzz before a yes
