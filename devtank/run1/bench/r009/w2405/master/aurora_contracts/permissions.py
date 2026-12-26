"""Permission model. Deny by default. Every rule here has a test in tests/test_permissions.py."""
import time
from dataclasses import dataclass

ROLES = ("Owner", "Admin", "Member", "Viewer", "Guest")
CLASSES = ("open", "internal", "confidential", "restricted")
# Effects the safety gate knows. HOLD effects wait for a person.
EFFECTS = ("read", "write", "send", "delete", "pay", "access", "credential", "outside_write")
HOLD = frozenset({"send", "delete", "pay", "access", "credential", "outside_write"})
NEVER_RELAXABLE = frozenset({"pay", "access", "credential"})
_ROLE_EFFECTS = {
    "Owner": frozenset(EFFECTS), "Admin": frozenset(EFFECTS),
    "Member": frozenset(EFFECTS) - {"access"},
    "Viewer": frozenset({"read"}), "Guest": frozenset({"read", "write"}),
}

class Refused(Exception):
    pass

@dataclass(frozen=True)
class Principal:
    id: str
    role: str
    kind: str = "person"            # person | agent
    desktops: frozenset = frozenset()
    clearance: str = "internal"
    owner: str = ""                 # agents have a person who owns them
    admin_of: frozenset = frozenset()  # delegated admin desktops
    expires: float = 0.0            # guests: end date, epoch seconds
    authenticated: bool = True

DELEGABLE = ("Owner", "Admin", "Member")   # a Viewer or Guest is never a delegated admin

@dataclass(frozen=True)
class Group:
    """A group as AURORA records it. Its class comes from this record, never from the caller."""
    id: str
    desktop: str
    cls: str
    private: bool = False
    members: frozenset = frozenset()

def rank(c):
    if c not in CLASSES:
        raise Refused("unknown classification: %s" % c)
    return CLASSES.index(c)

def alive(p, now=None):
    """Refuse a principal that may do nothing at all. No clock given means the real clock."""
    if p is None or not p.authenticated:
        raise Refused("not signed in")
    if p.role not in ROLES:
        raise Refused("unknown role")
    if p.kind not in ("person", "agent"):
        raise Refused("unknown kind")
    if p.kind == "agent" and not p.owner:
        raise Refused("agent without an owner")
    if p.role == "Guest" and (not p.expires or (time.time() if now is None else now) >= p.expires):
        raise Refused("guest access ended")

def delegated(p):
    return p.admin_of if p.role in DELEGABLE else frozenset()

def classify_output(sources):
    """An artifact takes the highest classification of anything it was made from."""
    return max(sources, key=rank, default="open")

def check(p, effect, desktop, data_class="open", target_class=None, now=None):
    """Raise Refused unless the principal may even ask for this effect."""
    alive(p, now)
    if effect not in EFFECTS:
        raise Refused("unknown effect: %s" % effect)
    admin_of = delegated(p)
    if effect not in _ROLE_EFFECTS[p.role] and not (effect == "access" and desktop in admin_of):
        raise Refused("role %s may not %s" % (p.role, effect))
    if p.role != "Owner" and desktop not in p.desktops and desktop not in admin_of:
        raise Refused("not on desktop %s" % desktop)
    if rank(data_class) > rank(p.clearance):
        raise Refused("clearance too low")
    if target_class is not None and effect != "read" and rank(data_class) > rank(target_class):
        raise Refused("classified data may not flow into a lower place")

def check_group(p, effect, group, desktop, sources=None, now=None):
    """Entry to a group, and what may be put into it. sources: the classes of everything the content
    was made from, as AURORA recorded them; [] means typed fresh; None means unknown and is refused."""
    if group is None:
        raise Refused("unknown group")
    if desktop != group.desktop:
        raise Refused("that group is not on desktop %s" % desktop)
    alive(p, now)
    if (group.private or p.role == "Guest") and p.id not in group.members:
        raise Refused("not a member of this group")
    check(p, effect, desktop, data_class=group.cls, now=now)
    if effect != "read":
        if sources is None:
            raise Refused("name what this was made from")
        check(p, effect, desktop, data_class=classify_output(sources), target_class=group.cls, now=now)

def may_approve(approver, requester_id, effect, desktop):
    """Only a signed-in person approves; never an agent; never Viewer or Guest."""
    if approver is None or approver.kind != "person":
        return False
    try:
        alive(approver)
    except Refused:
        return False
    if approver.role == "Owner":
        return True
    if approver.role == "Admin" or desktop in delegated(approver):
        return desktop in approver.desktops or desktop in delegated(approver)
    if approver.role == "Member":
        # a member approves their own effects, or their agent's, but never access changes
        return effect != "access" and desktop in approver.desktops and approver.id == requester_id
    return False
