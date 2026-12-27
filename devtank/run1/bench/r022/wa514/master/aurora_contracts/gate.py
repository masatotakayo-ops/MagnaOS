"""One safety gate for every effect. Returns allow, hold, or block. Approvals are single use."""
import hashlib, itertools, json
from . import permissions as perm

ALLOW, HOLD, BLOCK = "allow", "hold", "block"
_ORDER = {ALLOW: 0, HOLD: 1, BLOCK: 2}

class Held(Exception):
    def __init__(self, item):
        super().__init__("held for a person: %s" % item["summary"])
        self.item = item

def digest(op, args):
    return hashlib.sha256(json.dumps([op, args], sort_keys=True, default=str).encode()).hexdigest()

class Gate:
    def __init__(self, relaxed=(), second_person=False):
        bad = set(relaxed) & perm.NEVER_RELAXABLE
        if bad:
            raise ValueError("a rule may never relax: %s" % sorted(bad))
        self.relaxed = frozenset(relaxed)
        self.second_person = lambda: second_person      # a callable, so it is wiring and not Ledger state
        self.pending = {}
        self._approved = {}
        self._n = itertools.count(1)

    def verdict(self, effect, screen=None):
        """screen is an outside opinion (Hover). The stricter of the two wins."""
        ours = HOLD if effect in perm.HOLD and effect not in self.relaxed else ALLOW
        if screen is None:
            return ours
        theirs = screen if screen in _ORDER else BLOCK
        return max(ours, theirs, key=_ORDER.get)

    def pass_through(self, p, op, args, effect, desktop, screen=None, approval=None, **kw):
        labels = perm.check(p, effect, desktop, **kw)
        v = self.verdict(effect, screen)
        if v == BLOCK:
            raise perm.Refused("blocked by the safety gate")
        if v == ALLOW:
            return
        key = digest(op, args)
        if approval is not None:
            if self._approved.pop(approval, None) == (key, p.id, desktop):
                return
            raise perm.Refused("approval does not match this action, or was already used")
        item = {"id": "D%d" % next(self._n), "summary": op, "effect": effect,
                "desktop": desktop, "requester": p.id, "owner": p.owner or p.id, "digest": key, "labels": sorted(set(labels))}
        self.pending[item["id"]] = item
        raise Held(item)

    def approve(self, item_id, approver):
        item = self.pending.get(item_id)
        if item is None:
            raise perm.Refused("nothing to approve")
        if not perm.may_approve(approver, item["owner"], item["effect"], item["desktop"], self.second_person()):
            if approver.id == item["owner"] and perm.may_refuse(approver, item["owner"], item["effect"], item["desktop"]):
                raise perm.Refused("you asked for this access change, so another admin or the owner must approve it")
            raise perm.Refused("this person may not approve it")
        if not all(perm.cleared(approver, c) for c in item["labels"]):
            raise perm.Refused("the approver is not cleared for what this action touches")
        del self.pending[item_id]
        token = "ok-" + item_id
        self._approved[token] = (item["digest"], item["requester"], item["desktop"])
        return token
