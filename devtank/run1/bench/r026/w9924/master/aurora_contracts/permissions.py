"""Permission model. Deny by default. Every rule here has a test in tests/test_permissions.py."""
import os, time
from dataclasses import dataclass

ROLES = ("Owner", "Admin", "Member", "Viewer", "Guest")
CLASSES = ("open", "internal", "confidential", "restricted")
# A label is a level ("internal") or an area and a level ("Personnel: confidential"), as the mockup writes it.
# A level clearance never opens an area: the area label itself must be in Principal.grants.
KINDS = ("person", "agent")
PERSONAL = "p_"     # key prefix of a person's own desktop; nobody else reaches it
# Effects the safety gate knows. HOLD effects wait for a person.
EFFECTS = ("read", "write", "send", "delete", "pay", "access", "credential", "outside_write")
HOLD = frozenset({"send", "delete", "pay", "access", "credential", "outside_write"})
NEVER_RELAXABLE = frozenset({"pay", "access", "credential"})
_ROLE_EFFECTS = {
    "Owner": frozenset(EFFECTS), "Admin": frozenset(EFFECTS),
    "Member": frozenset(EFFECTS) - {"access"},
    "Viewer": frozenset({"read"}), "Guest": frozenset({"read", "write"}),
}

def second_person():
    """The one setting for the second-person rule on access changes. OFF unless AURORA_SECOND_PERSON is
    "on": the owner has not decided the rule. Any other word is an error, never a silent off."""
    value = os.environ.get("AURORA_SECOND_PERSON") or "off"
    if value not in ("on", "off"):
        raise ValueError("AURORA_SECOND_PERSON must be on or off, not %r" % value)
    return value == "on"

class Refused(Exception):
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
    sources = list(data_class) if isinstance(data_class, (tuple, list, set, frozenset)) else [data_class]
    if p.kind == "agent" and effect != "read":      # what an agent is cleared for taints what it writes
        sources += sorted(p.grants)
        if rank(p.clearance) > CLASSES.index("internal"):
            sources.append(p.clearance)
    if not all(cleared(p, s) for s in sources):
        raise Refused("clearance too low")
    if target_class is None:
        return sources
    if not cleared(p, target_class):
        raise Refused("not cleared for that place")
    if effect != "read" and not all(covers(target_class, s) for s in sources):
        raise Refused("classified data may not flow into a lower place")
    return sources + [target_class]

def enter(p, desktop, place):
    """The place must be known, on the named desktop, and open to this principal."""
    signed_in(p)
    if place is None:
        raise Refused("unknown place")
    if place.desktop != desktop:
        raise Refused("that place is on another desktop")
    if (place.private or p.role == "Guest") and p.id not in place.members:
        raise Refused("not a member of that place")

def may_approve(approver, requester_id, effect, desktop):
    """Only a signed-in person approves; never an agent; never Viewer or Guest."""
    if approver is None or not approver.authenticated or approver.kind != "person":
        return False
    if approver.role == "Owner":
        return True
    # with the setting on, an access change needs a second person: the asker's own yes never widens access
    if effect == "access" and approver.id == requester_id and not desktop.startswith(PERSONAL) and second_person():
        return False
    if approver.role == "Admin" or delegated(approver, desktop):
        return desktop in approver.desktops or delegated(approver, desktop)
    if approver.role == "Member":
        # a member approves their own effects, or their agent's, but never access changes
        return effect != "access" and desktop in approver.desktops and approver.id == requester_id
    return False

def may_refuse(approver, requester_id, effect, desktop):
    """A no widens nothing: an admin who may not approve their own access change may still take it back."""
    return may_approve(approver, "" if effect == "access" else requester_id, effect, desktop)
