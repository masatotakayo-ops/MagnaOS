import sys
from pathlib import Path
M=Path(__file__).resolve().parent/"master"
def sub(f,old,new,n=1):
    p=M/f; t=p.read_text(); assert t.count(old)==n,(f,old,t.count(old)); p.write_text(t.replace(old,new))
P="aurora_contracts/permissions.py"
t=(M/P).read_text()
head=t[:t.index("class Refused")]
new=head.replace('from dataclasses import dataclass\n','import time\nfrom dataclasses import dataclass\n')
new=new.replace('CLASSES = ("open", "internal", "confidential", "restricted")\n','''CLASSES = ("open", "internal", "confidential", "restricted")
# A label is a level ("internal") or an area and a level ("Personnel: confidential"), as the mockup writes it.
# A level clearance never opens an area: the area label itself must be in Principal.grants.
KINDS = ("person", "agent")
''')
new+='''class Refused(Exception):
    pass

@dataclass(frozen=True)
class Principal:
    id: str
    role: str
    kind: str = "person"            # person | agent
    desktops: frozenset = frozenset()
    clearance: str = "internal"     # a level
    owner: str = ""                 # agents have a person who owns them
    admin_of: frozenset = frozenset()  # delegated admin desktops
    expires: float = 0.0            # guests: end date, epoch seconds
    authenticated: bool = True
    grants: frozenset = frozenset()    # area labels, e.g. "Personnel: confidential"

@dataclass(frozen=True)
class Place:
    """A group or room as the workspace records it. Adapters read the label here, never from a caller."""
    desktop: str
    label: str = "open"
    private: bool = False
    members: frozenset = frozenset()

def label(text):
    """(area, level number). Anything not understood is Refused."""
    if isinstance(text, str):
        area, sep, level = text.rpartition(": ")
        if level in CLASSES and (not sep or (area and level != "open")):
            return area, CLASSES.index(level)
    raise Refused("unknown classification: %r" % (text,))

def rank(c):
    return label(c)[1]

def covers(target, source):
    """May what carries the source label be written where the target label rules?"""
    (ta, tr), (sa, sr) = label(target), label(source)
    return tr >= sr and (sa == ta or (not sa and sr <= CLASSES.index("internal")))

def cleared(p, data_class):
    area, level = label(data_class)
    if level == 0:
        return True
    if p.role == "Guest":            # classified groups are never offered to guests
        return False
    if area:
        return data_class in p.grants
    own_area, own = label(p.clearance)
    return not own_area and level <= own

def classify_output(sources):
    """An artifact keeps the highest classification of anything it was made from. Two areas that do
    not cover each other are both kept, as a tuple: no single place may then take it."""
    found = set(sources)
    top = sorted(a for a in found if not any(b != a and covers(b, a) for b in found))
    if not top:
        return "open"
    return top[0] if len(top) == 1 else tuple(top)

def signed_in(p, now=None):
    """Who may act at all. Used by check() and by the settings contract."""
    if p is None or not p.authenticated:
        raise Refused("not signed in")
    if p.role not in ROLES:
        raise Refused("unknown role")
    if p.kind not in KINDS:
        raise Refused("unknown kind")
    if p.kind == "agent" and not p.owner:
        raise Refused("agent without an owner")
    if p.kind == "agent" and p.role in ("Owner", "Admin"):
        raise Refused("an agent is a member, never an owner or admin")
    if p.role == "Guest" and (not p.expires or (time.time() if now is None else now) >= p.expires):
        raise Refused("guest access ended")

def delegated(p, desktop):
    """Delegated admin counts only for someone who may already change things."""
    return p.role in ("Owner", "Admin", "Member") and desktop in p.admin_of

def check(p, effect, desktop, data_class="open", target_class=None, now=None):
    """Raise Refused unless the principal may even ask for this effect. data_class is a label or the
    labels of the sources; target_class is the label of the place read or written."""
    signed_in(p, now)
    if effect not in EFFECTS:
        raise Refused("unknown effect: %s" % effect)
    if effect not in _ROLE_EFFECTS[p.role] and not (effect == "access" and delegated(p, desktop)):
        raise Refused("role %s may not %s" % (p.role, effect))
    if p.role != "Owner" and desktop not in p.desktops and not delegated(p, desktop):
        raise Refused("not on desktop %s" % desktop)
    sources = [data_class] if isinstance(data_class, str) else list(data_class)
    if p.kind == "agent" and effect != "read":      # what an agent is cleared for taints what it writes
        sources += sorted(p.grants)
        if rank(p.clearance) > CLASSES.index("internal"):
            sources.append(p.clearance)
    if not all(cleared(p, s) for s in sources):
        raise Refused("clearance too low")
    if target_class is None:
        return
    if not cleared(p, target_class):
        raise Refused("not cleared for that place")
    if effect != "read" and not all(covers(target_class, s) for s in sources):
        raise Refused("classified data may not flow into a lower place")

def enter(p, desktop, place):
    """The place must be known, on the named desktop, and open to this principal."""
    signed_in(p)
    if place is None:
        raise Refused("unknown place")
    if place.desktop != desktop:
        raise Refused("that place is on another desktop")
    if (place.private or p.role == "Guest") and p.id not in place.members:
        raise Refused("not a member of that place")

'''
new+=t[t.index("def may_approve"):].replace('if approver.role == "Admin" or desktop in approver.admin_of:','if approver.role == "Admin" or delegated(approver, desktop):').replace('return desktop in approver.desktops or desktop in approver.admin_of','return desktop in approver.desktops or delegated(approver, desktop)')
new=new.replace('''    if approver is None or not approver.authenticated or approver.kind != "person":
        return False''','''    if approver is None or not approver.authenticated or approver.kind != "person":
        return False
    if approver.role not in ("Owner", "Admin", "Member"):
        return False''')
(M/P).write_text(new)
S="aurora_contracts/settings.py"
sub(S,'''        if p is None or not p.authenticated:
            raise perm.Refused("not signed in")
        if s["scope"] == "desktop":''','''        perm.signed_in(p)
        if s["scope"] == "desktop":''')
sub(S,'(scope == "desktop" and where in p.admin_of)','(scope == "desktop" and perm.delegated(p, where))')
sub("aurora_contracts/front.py",'expires=float(c.get("aurora_guest_until", 0)))','expires=float(c.get("aurora_guest_until", 0)),\n            grants=frozenset(c.get("aurora_grants", [])))')
B="aurora_contracts/adapters/base.py"
sub(B,'''    def __init__(self, transport, gate, ledger):
        self.transport, self.gate, self.ledger = transport, gate, ledger''','''    place_param = None    # the argument that names a group or room, for adapters that have places

    def __init__(self, transport, gate, ledger, places=None):
        self.transport, self.gate, self.ledger = transport, gate, ledger
        self.places = dict(places or {})   # name -> permissions.Place, from the workspace's own records''')
sub(B,'''        self.gate.pass_through(p,''','''        if self.place_param:
            if "target_class" in checks:
                raise perm.Refused("the label of a place comes from the workspace, not the caller")
            if self.place_param in op.params:
                name = args[self.place_param]
                place = self.places.get(name) if isinstance(name, str) else None
                perm.enter(p, desktop, place)
                checks["target_class"] = place.label
            elif op.effect != "read":      # a new group or direct message carries no label yet
                checks["target_class"] = "open"
        self.gate.pass_through(p,''')
Z="aurora_contracts/adapters/buzz.py"
sub(Z,'''    component = "buzz"
''','''    component = "buzz"
    place_param = "channel"
''')
sub(Z,'''    ops = (
        Op("post",''','''    ops = (
        Op("read_group", "read", "buzz.query", "Show what was said in that group", ("channel",)),
        Op("post",''')
sub(Z,'''        tags, content = [], args.get("text", "")''','''        if op.name == "read_group":
            return {"query": [{"#h": [args["channel"]]}]}
        tags, content = [], args.get("text", "")''')
sub("aurora_contracts/adapters/livekit.py",'''    component = "livekit"
''','''    component = "livekit"
    place_param = "room"
''')
sub("tools/extract_surface.py",'''spec["hover.judge"]''','''spec["buzz.query"] = ("buzz", "crates/buzz-relay/src/router.rs", [r'\\.route\\("/query", post'])
spec["hover.judge"]''')
import json
p=M/"aurora_contracts/data/surface.json"; d=json.loads(p.read_text())
d["buzz.query"]={"commit":"82f5941","ref":"buzz/crates/buzz-relay/src/router.rs:519"}
p.write_text(json.dumps(d,indent=1,sort_keys=True)+"\n")
# existing adapter tests now register the places they use
A="tests/test_adapters.py"
sub(A,'ad, sent = make(A.Buzz, ledger)\n','ad, sent = make(A.Buzz, ledger, places={"c": perm.Place("plant")})\n')
sub(A,'for op, kind in A.Buzz.KINDS.items():','for op in ad.by_name:')
sub(A,'ad, sent = make(A.LiveKit, ledger)\n','ad, sent = make(A.LiveKit, ledger, places={"m": perm.Place("plant")})\n')
