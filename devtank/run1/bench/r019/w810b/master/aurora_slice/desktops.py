"""Desktops are a list, not names in code. The team desktops are the realm groups a token names.
Every Owner, Admin, and Member also has one personal desktop, "~" plus their id, where they are
their own delegated admin and nobody else, not even an Owner, gets in.

A desktop's engine is made the first time someone who works there opens it, so a new realm group
needs no code change and no restart. Its story is saved beside its Ledger: the same after a restart."""
import dataclasses, glob, json, os, re, threading

from aurora_contracts import permissions as perm
from aurora_contracts.adapters.buzz import plan_group
from . import core

PERSONAL = "~"
NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,31}")          # also a folder name, so nothing else passes
SUBJECT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
WORKERS = ("Owner", "Admin", "Member")

def personal(p):
    """The id of this person's own desktop, or None: agents, Viewers, and Guests have none."""
    if p.kind == "person" and p.role in WORKERS and SUBJECT.fullmatch(p.id):
        return PERSONAL + p.id
    return None

def teams(p):
    """Desktops the realm gives this person. A group may never name a personal desktop."""
    return sorted(d for d in p.desktops | p.admin_of if NAME.fullmatch(d))

def listed(p):
    return teams(p) + ([personal(p)] if personal(p) else [])

def view(p, desktop):
    """The Principal as it is on that one desktop, or Refused with the rule that refused."""
    if desktop.startswith(PERSONAL):
        if desktop != personal(p):
            raise perm.Refused("a personal desktop opens only for its own person")
        return dataclasses.replace(p, desktops=frozenset({desktop}), admin_of=frozenset({desktop}))
    if not NAME.fullmatch(desktop):
        raise perm.Refused("not a desktop name")
    clean = lambda names: frozenset(n for n in names if NAME.fullmatch(n))
    return dataclasses.replace(p, desktops=clean(p.desktops), admin_of=clean(p.admin_of))

def configured(desktop):
    """The shipped story for this desktop if there is one, found by what the file says."""
    files = [os.path.join(core.CONFIG, "story.json")] + sorted(glob.glob(os.path.join(core.CONFIG, "story_*.json")))
    for f in files:
        with open(f) as h:
            story = json.load(h)
        if story.get("desktop") == desktop:
            return story
    return None

def new_story(desktop, p, admin):
    story = configured(desktop)
    if story is None:
        with open(os.path.join(core.CONFIG, "story.json")) as h:
            story = json.load(h)
        mine = desktop.startswith(PERSONAL)
        story.update(desktop=desktop, person={"id": p.id, "role": p.role},
                     group="My notes" if mine else desktop.capitalize() + " leads")
        story["request"] = "Chase the delayed shipment in %s with %s and tell %s" % (
            story["file"], story["supplier"], story["group"])
    own = desktop.startswith(PERSONAL) or p.role in ("Owner", "Admin")     # else the workspace admin asks
    story["setup_by"] = {"id": p.id, "role": p.role} if own and configured(desktop) is None \
        else {"id": admin, "role": "Admin"}
    return story

def make_group(app):
    """The AURORA group in Buzz: a private stream, the person as member, the agent as bot.
    Buzz's own 'group' type refuses agents, and a direct message stops at 9 people."""
    buzz, d = app.buzz_mock, app.story["desktop"]
    here, mine = frozenset({d}), frozenset({d}) if d.startswith(PERSONAL) else frozenset()
    person = perm.Principal(app.story["person"]["id"], app.story["person"]["role"], desktops=here, admin_of=mine)
    by = app.setup_by
    admin = perm.Principal(by["id"], by["role"], desktops=here, admin_of=mine)
    cid = buzz.channel(app.channel)
    members = [(admin, admin.id), (person, person.id)] if admin.id != person.id else [(person, person.id)]
    agent = app.agent_for(person)
    plan = plan_group(members + [(agent, agent.id)], d, name=app.story["group"], channel=cid)
    # AURORA's checker reads the group back before a job is Done, so it has to be a member too
    plan.append(("add_member", {"channel": cid, "pubkey": "checker", "member_kind": "agent"}))
    buzz.pubkey("checker")
    app.set_up_group(admin, cid, plan)        # held in Decide: nothing reaches Buzz before a yes

class Desktops:
    def __init__(self, data, build=core.Slice, group=make_group, admin="ada"):
        self.data, self.build, self.group, self.admin = data, build, group, admin
        self.apps, self.locks, self.making = {}, {}, threading.Lock()
        for d in self.saved():               # after a restart every desktop recovers at once
            self._load(d)

    def saved(self):
        if not os.path.isdir(self.data):
            return []
        return sorted(d for d in os.listdir(self.data) if os.path.isfile(os.path.join(self.data, d, "story.json")))

    def _load(self, d, story=None):
        folder = os.path.join(self.data, d)
        path = os.path.join(folder, "story.json")
        if story is None:
            with open(path) as h:
                story = json.load(h)
        # setup_by stays out of the story the engine marks its Ledger with, so older Ledgers still open
        app = self.build(dict({k: v for k, v in story.items() if k != "setup_by"}, folder=core.CONFIG), folder)
        app.setup_by = story["setup_by"]
        if not os.path.exists(path):
            with open(path + ".new", "w") as h:
                json.dump(story, h)
            os.replace(path + ".new", path)
        self.apps[d], self.locks[d] = app, threading.RLock()
        if self.group:
            self.group(app)

    def open(self, p, asked=None):
        """(Principal on that desktop, desktop, engine, lock), or Refused."""
        if p.kind != "person":
            raise perm.Refused("people only")
        desktop = asked if asked is not None else next(iter(listed(p)), None)
        if desktop is None:
            raise perm.Refused("this person has no desktop")
        here = view(p, desktop)
        perm.check(here, "read", desktop, data_class="internal")
        with self.making:
            if desktop not in self.apps:
                # An Owner passes perm.check everywhere, but cannot invent a desktop the realm lacks
                if desktop not in listed(p):
                    raise perm.Refused("no such desktop")
                if p.role not in WORKERS:
                    raise perm.Refused("nobody who can work here has opened this desktop yet")
                self._load(desktop, new_story(desktop, here, self.admin))
        return here, desktop, self.apps[desktop], self.locks[desktop]
