"""The Admin door: people and roles from Keycloak, desktops and budgets from the engines.

The law this file keeps:
1. A token is a copy of a right. After AURORA changes a role, a token that disagrees with the new role and
   was issued before the change (plus SKEW) is refused at the one place every door reads a token.
2. The screen offers exactly what the door accepts: may_offer and may_decide are the only rules, and both
   the list and the change call them.
3. A role is a workspace right, so only an Owner or Admin role changes it (never a delegated or personal
   desktop admin), and it is held on the workspace, never on a desktop.
4. Budgets use the door that exists (Slice.set_budget, held in that desktop's Decide). This file only reads them.

kc is the Keycloak port: users() -> [{id, username, name, role, desktops}], groups(), set_role(id, role).

Two names for one person (found folding E0141 onto E0136): a token carries the Keycloak subject, but AURORA
knows a wizard-made person by user name (first_run.person). So the door reads the token BEFORE the rename,
the record is kept by subject, and everything a person sees or decides uses the AURORA name.
people is first_run's roster: name -> {sub, role, desktops}."""
import base64, dataclasses, json, os, threading, time
from aurora_contracts import gate as gates, permissions as perm
from . import desktops
from .ledger import replay
from .restore import table

GIVE = ("Admin", "Member", "Viewer")     # never Owner; a Guest needs an end date, which this door cannot set
BOSSES = ("Owner", "Admin")
SKEW = 30                                # seconds two clocks may differ; it only ever touches a mismatched token
PLACE = "_workspace"                     # no desktop can have this name

def issued(token):
    """iat of a token that identity.authenticate has ALREADY accepted. 0 (refused on a mismatch) if absent."""
    body = token.split(".")[1]
    try:
        return float(json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4))).get("iat", 0))
    except (ValueError, TypeError, AttributeError):
        return 0.0

def boss(p):
    if p.kind != "person" or p.role not in BOSSES:
        raise perm.Refused("only an Owner or an Admin uses the Admin center")

def may_offer(actor, user):
    """The roles actor may ask to give this person."""
    if actor.kind != "person" or actor.role not in BOSSES or user["id"] == actor.id or user["role"] == "Owner":
        return []
    return [r for r in GIVE if r != user["role"]]

def _there(p):
    return dataclasses.replace(p, desktops=p.desktops | {PLACE})

def may_decide(approver, item):
    return (approver.kind == "person" and approver.role in BOSSES and approver.id != item["user"]
            and perm.may_approve(_there(approver), item["by"].id, "access", PLACE))

class Admin:
    def __init__(self, top, kc, boards, clock=time.time, people=dict):
        """Make this before anything commits to the workspace Ledger."""
        self.top, self.kc, self.boards, self.clock, self.people = top, kc, boards, clock, people
        self.record = dict(table(json.loads(json.dumps(replay(top.ledger.events))), "admin.role"))
        top.ledger.watched["admin"] = lambda: {"admin.role[%s]" % k: dict(v) for k, v in self.record.items()}
        self.gate, self.pending, self.lock = gates.Gate(), {}, threading.RLock()

    # ---- the door
    def door(self, p, token):
        r = self.record.get(p.id)
        if r and p.role != r["role"] and issued(token) <= r["at"] + SKEW:
            raise perm.Refused("your role changed: sign in again")
        return p

    # ---- names
    def _all(self):
        """Keycloak's people under the names AURORA uses; sub stays the Keycloak subject."""
        names = {r["sub"]: n for n, r in self.people().items()}
        return [dict(u, sub=u["id"], id=names.get(u["id"], u["id"])) for u in self.kc.users()]

    def roster(self, made):
        """The wizard's roster with the roles as they are now, for the code that reads roles from it."""
        return {n: dict(r, role=self.record[r["sub"]]["role"]) if r["sub"] in self.record else r
                for n, r in made.items()}

    # ---- what the window shows
    def view(self, p):
        boss(p)
        users = self._all()
        with self.lock:
            waiting = [{"id": i, "user": x["user"], "name": x["name"], "role": x["role"], "was": x["was"],
                        "may_decide": may_decide(p, x)} for i, x in self.pending.items()]
        return {"you": p.id, "users": [dict(u, offer=may_offer(p, u)) for u in users],
                "waiting": waiting, "desktops": [self._desk(p, g) for g in sorted(self.kc.groups())
                                                 if desktops.GROUP.fullmatch(g) and not desktops.reserved(g)]}

    def _desk(self, p, g):
        try:
            q, _key = desktops.resolve(p, g, known=tuple(self.boards.apps))
        except perm.Refused:
            return {"key": g, "on": False}            # no figures of a desktop this person may not read
        app, lock = self.boards.get(g)
        try:
            perm.check(q, "access", g)
            may = True
        except perm.Refused:
            may = False
        with lock:
            asked = [{"id": i, "amount": s["args"]["amount"],
                      "may_decide": perm.may_approve(q, app.board.decide[i]["owner"], "access", g)}
                     for i, s in app.then.items() if (s or {}).get("do") == "budget" and i in app.board.decide]
            out = {"key": g, "on": True, "may_change": may, "waiting": asked,
                   "spent": sum(j.spent_money for j in app.jobs.values() if j.desktop == g),
                   "limit": app.caps.get(g, app.story.get("desktop_budget", app.story.get("budget")))}
        self.top.anchor(g, app.ledger)
        return out

    # ---- changing a role: asked, held, decided, done
    def _user(self, uid):
        found = [u for u in self._all() if u["id"] == uid]
        if not found:
            raise perm.Refused("no such person")
        return found[0]

    def _note(self, by, act, obj):
        with self.top.ledger.lock:
            self.top.ledger.emit("admin.action", by, "workspace", data={"cat": "role", "act": act, "obj": obj})

    def ask(self, p, uid, role):
        boss(p)
        with self.lock:
            u = self._user(uid)
            if role not in may_offer(p, u):
                raise perm.Refused("that role change is not allowed")
            for i, x in self.pending.items():
                if (x["user"], x["role"]) == (uid, role):
                    return i
            args = {"user": uid, "role": role}
            try:
                self.gate.pass_through(_there(p), "role.set", args, "access", PLACE)
            except gates.Held as h:
                self.pending[h.item["id"]] = dict(args, name=u["name"], was=u["role"], by=p)
                self._note(p.id, "asked", "%s %s to %s" % (u["username"], u["role"], role))
                return h.item["id"]
            raise perm.Refused("the gate did not hold an access change")

    def decide(self, p, item_id, decision):
        boss(p)
        with self.lock:
            x = self.pending.get(item_id)
            if x is None:
                raise perm.Refused("nothing to decide")
            if decision == "deny":
                del self.pending[item_id], self.gate.pending[item_id]
                self._note(p.id, "denied", "%s to %s" % (x["user"], x["role"]))
                return {"done": "denied"}
            if decision != "approve":
                raise perm.Refused("approve or deny")
            if not may_decide(p, x):
                raise perm.Refused("this person may not approve it")
            u, asker = self._user(x["user"]), self._user(x["by"].id)
            if asker["role"] not in BOSSES or u["role"] == "Owner":      # the world moved since it was asked
                del self.pending[item_id], self.gate.pending[item_id]
                raise perm.Refused("that request is no longer allowed; it was dropped")
            token = self.gate.approve(item_id, _there(p))
            del self.pending[item_id]
            args = {"user": x["user"], "role": x["role"]}
            self.gate.pass_through(_there(x["by"]), "role.set", args, "access", PLACE, approval=token)
            self._hold(u["sub"], x["role"])           # refuse old tokens first: a failure here fails closed
            self.kc.set_role(u["sub"], x["role"])
            self._hold(u["sub"], x["role"])           # and count from when Keycloak has it
            self._note(p.id, "set", "%s %s to %s" % (u["username"], u["role"], x["role"]))
            return {"done": "approved", "role": x["role"]}

    def _hold(self, uid, role):
        with self.top.ledger.lock:
            self.record[uid] = {"role": role, "at": self.clock()}
            self.top.ledger.commit("aurora", "role " + uid)

def page(html):
    """The served page with the mockup's Admin center window fed by this API."""
    with open(os.path.join(os.path.dirname(__file__), "admin_screen.js"), "rb") as f:
        script = f.read()
    head, mark, tail = html.rpartition(b"\n}\n\n</script>")
    if not mark:
        raise RuntimeError("the page's closing block was not found")
    return head + b"\n" + script + mark + tail
