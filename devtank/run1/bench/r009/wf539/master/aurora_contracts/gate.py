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
    def __init__(self, relaxed=()):
        bad = set(relaxed) & perm.NEVER_RELAXABLE
        if bad:
            raise ValueError("a rule may never relax: %s" % sorted(bad))
        self.relaxed = frozenset(relaxed)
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
        perm.check(p, effect, desktop, **kw)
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
        raise Held(self.hold(p, op, args, effect, desktop))

    def hold(self, p, op, args, effect, desktop, via=None):
        """Put an item in front of a person, whatever the rules say. via names the adapter that
        must carry the answer out, so a bare approve() cannot use it up."""
        item = {"id": "D%d" % next(self._n), "summary": op, "effect": effect, "via": via,
                "desktop": desktop, "requester": p.id, "owner": p.owner or p.id, "digest": digest(op, args)}
        self.pending[item["id"]] = item
        return item

    def may_close(self, item_id, approver):
        item = self.pending.get(item_id)
        if item is None:
            raise perm.Refused("nothing to approve")
        if not perm.may_approve(approver, item["owner"], item["effect"], item["desktop"]):
            raise perm.Refused("this person may not approve it")
        return item

    def drop(self, item_id):
        self.pending.pop(item_id, None)

    def approve(self, item_id, approver):
        item = self.may_close(item_id, approver)
        if item["via"]:
            raise perm.Refused("answer this item through %s" % item["via"])
        del self.pending[item_id]
        token = "ok-" + item_id
        self._approved[token] = (item["digest"], item["requester"], item["desktop"])
        return token
