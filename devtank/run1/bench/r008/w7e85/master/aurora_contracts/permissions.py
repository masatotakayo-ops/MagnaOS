"""Permission model. Deny by default. Every rule here has a test in tests/test_permissions.py."""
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

def rank(c):
    return CLASSES.index(c)

def classify_output(sources):
    """An artifact takes the highest classification of anything it was made from."""
    return max(sources, key=rank, default="open")

def check(p, effect, desktop, data_class="open", target_class=None, now=0.0):
    """Raise Refused unless the principal may even ask for this effect."""
    if p is None or not p.authenticated:
        raise Refused("not signed in")
    if effect not in EFFECTS:
        raise Refused("unknown effect: %s" % effect)
    if p.role not in ROLES:
        raise Refused("unknown role")
    if p.kind == "agent" and not p.owner:
        raise Refused("agent without an owner")
    if p.role == "Guest" and (not p.expires or now >= p.expires):
        raise Refused("guest access ended")
    if effect not in _ROLE_EFFECTS[p.role] and not (effect == "access" and desktop in p.admin_of):
        raise Refused("role %s may not %s" % (p.role, effect))
    if p.role != "Owner" and desktop not in p.desktops and desktop not in p.admin_of:
        raise Refused("not on desktop %s" % desktop)
    if rank(data_class) > rank(p.clearance):
        raise Refused("clearance too low")
    if target_class is not None and effect != "read" and rank(data_class) > rank(target_class):
        raise Refused("classified data may not flow into a lower place")

def may_approve(approver, requester_id, effect, desktop):
    """Only a signed-in person approves; never an agent; never Viewer or Guest."""
    if approver is None or not approver.authenticated or approver.kind != "person":
        return False
    if approver.role == "Owner":
        return True
    if approver.role == "Admin" or desktop in approver.admin_of:
        return desktop in approver.desktops or desktop in approver.admin_of
    if approver.role == "Member":
        # a member approves their own effects, or their agent's, but never access changes
        return effect != "access" and desktop in approver.desktops and approver.id == requester_id
    return False
