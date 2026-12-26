import sys
root = sys.argv[1]
def sub(path, old, new, n=1):
    p = root + "/" + path
    s = open(p).read()
    assert s.count(old) == n, (path, old, s.count(old))
    open(p, "w").write(s.replace(old, new))

C = "aurora_slice/core.py"
sub(C, "from . import egress, hands,", "from . import admin_effects, egress, hands,")

old_budget = '''    @operation
    def set_budget(self, desktop, amount, p):
        """An owner or admin sets a desktop's budget. A job it stopped can then be approved."""
        perm.check(p, "access", desktop)
        if p.kind != "person":
            raise perm.Refused("only a person sets a budget")
        if type(amount) not in (int, float) or not 0 <= amount < 1e12:
            raise perm.Refused("a budget is a number, zero or more")
        self.caps[desktop] = float(amount)
'''
new_budget = '''    @operation
    def set_budget(self, desktop, amount, p):
        """An owner or admin asks for a desktop's budget. It changes only after an approval in Decide."""
        perm.check(p, "access", desktop)
        if p.kind != "person":
            raise perm.Refused("only a person sets a budget")
        if type(amount) not in (int, float) or not 0 <= amount < 1e12:
            raise perm.Refused("a budget is a number, zero or more")
        return self._hold_admin("set_budget", {"desktop": desktop, "amount": float(amount)}, p, desktop,
                                "Set the %s budget to %g" % (desktop, amount))

    @operation
    def setup_group(self, args, p):
        """Ask to make the group in Buzz. None: it is there already. Else the Decide item to approve."""
        desktop = self.story["desktop"]
        perm.check(p, "access", desktop)
        if os.path.exists(admin_effects.group_file(self.folder)):
            return None
        return self._hold_admin("setup_group", args, p, desktop,
                                "Set up the private group %s in Buzz" % args["channel"])

    def _admin(self, p):
        return admin_effects.Admin(lambda req: self._admin_do(req, p), self.gate, self.ledger)

    def _hold_admin(self, op, args, p, desktop, title):
        spec = {"do": "admin", "op": op, "args": args, "asker": encode(p)}
        for i, old in self.then.items():                 # asking twice is one item, not two
            if old == spec and i in self.board.decide:
                return i
        try:
            self._admin(p).call(p, op, desktop, args)
        except gates.Held as h:
            self._show(h.item, None, title, "admin", spec, body=json.dumps(args, sort_keys=True))
            return h.item["id"]
        raise perm.Refused("the gate did not hold it")

    def _admin_do(self, req, p):
        """Reached only through the adapter, after the gate took an approval."""
        op, args = req
        if op == "setup_group":
            admin_effects.make_group(self.buzz_mock, self.folder, args, p.id)
            return
        desktop, amount = args["desktop"], args["amount"]
        self.caps[desktop] = amount
'''
sub(C, old_budget, new_budget)
sub(C, '''                d["body"] = "Budget set to %g by %s. Approve to start." % (amount, p.id)
''', '''                d["body"] = "Budget set to %g by %s. Approve to start." % (amount, p.id)

    def _run_admin(self, x, key, resumed):
        spec, p = x["spec"], restore.who(x["spec"]["asker"])
        if resumed and spec["op"] == "setup_group":     # part of it may be done: ask a person again
            self.ledger.emit("admin.action", "aurora", x["desktop"],
                             data={"cat": "slice", "act": "outcome unknown, not repeated", "obj": spec["op"]})
            return
        if resumed:                                     # a budget is safe to set again
            self._regrant(x)
        try:
            self._admin(p).call(p, spec["op"], x["desktop"], spec["args"], approval=x["token"])
        except OSError:                                 # the relay failed: that yes is spent, ask again
            self.gate._approved.pop(x["token"], None)
            del self.doing[key]
            self._hold_admin(spec["op"], spec["args"], p, x["desktop"], "Try again: %s" % spec["op"])
            raise
''')
sub(C, '''        elif do == "send":
            self._run_send(job, x, key)
''', '''        elif do == "send":
            self._run_send(job, x, key)
        elif do == "admin":
            self._run_admin(x, key, resumed)
''')

S = "deploy/staging/slice_service.py"
s = open(root + "/" + S).read()
a, b = s.index("def make_group(app):"), s.index("def main():")
s = s[:a] + '''def request_group(app):
    """Ask for the AURORA group in Buzz: a private stream, the person as member, the agent as bot.
    Nothing is sent to Buzz here; the safety gate holds it until an admin approves it in Decide.
    Buzz's own 'group' type refuses agents, and a direct message stops at 9 people."""
    person = perm.Principal(app.story["person"]["id"], "Member", desktops=frozenset({app.story["desktop"]}))
    agent = app.agent_for(person)
    # only an admin may make a group (permissions: "access"), so the workspace admin is its creator
    admin = perm.Principal("ada", "Admin", desktops=person.desktops)
    plan = plan_group([(admin, admin.id), (person, person.id), (agent, agent.id)], app.story["desktop"],
                      name=app.story["group"], channel=app.buzz_mock.channel(app.channel))
    members = [[a["pubkey"], a["member_kind"]] for op, a in plan if op == "add_member"]
    # AURORA's checker reads the group back before a job is Done, so it has to be a member too
    members.append(["checker", "agent"])
    head = plan[0][1]
    return app.setup_group({"channel": app.channel, "name": head["name"], "type": head["type"],
                            "visibility": head["visibility"], "members": members}, admin)

''' + s[b:]
open(root + "/" + S, "w").write(s)
sub(S, "            make_group(apps[d])\n", "            request_group(apps[d])\n")
sub(S, '''                            app.set_budget(desktop, a["amount"], p)
''', '''                            reply = {"held": app.set_budget(desktop, a["amount"], p)}
''')

U = "deploy/staging/up_check.py"
sub(U, '''before = call(S + "/state", lena)[1]["sent"]        # a second run on the same ledger still passes
''', '''# the group and the budget are held by the safety gate: nothing changes until an admin approves, once
ada = token("ada")
for desk in ("plant", "finance"):
    st = call(S + "/state?desktop=" + desk, ada)[1]
    held = [i for i, d in st["decide"].items() if d["title"].startswith("Set up the private group")]
    for i in held:                                  # a later run finds the group already made
        who = lena if desk == "plant" else pete
        no = call(S + "/decide", who, {"id": i, "decision": "approve", "desktop": desk})
        check("%s group: a member cannot approve it" % desk, no == (409, {"error": "this person may not approve it"}), no)
        yes = {"id": i, "decision": "approve", "desktop": desk}
        first, again = call(S + "/decide", ada, yes), call(S + "/decide", ada, yes)
        check("%s group: an admin approves it once" % desk,
              first[0] == 200 and again == (409, {"error": "nothing to decide"}), (first[0], again))
before = call(S + "/state", lena)[1]["sent"]        # a second run on the same ledger still passes
''')

L = "deploy/staging/live_check.py"
sub(L, '''def approve(d, item, user):
    return call("/decide", user, {"id": item, "decision": "approve", "desktop": d})
''', '''def approve(d, item, user):
    return call("/decide", user, {"id": item, "decision": "approve", "desktop": d})

def budget_to(amount):
    """Ask for a budget, see that asking alone changes nothing, then approve it."""
    code, out = call("/budget", "ada", {"amount": amount, "desktop": "plant"})
    need(code == 200 and out.get("held") in state("plant", "ada")["open"], (code, out))
    need(approve("plant", out["held"], "lena")[0] == 409, "a member approved a budget")
    need(approve("plant", out["held"], "ada")[0] == 200, "admin could not approve")
    need(approve("plant", out["held"], "ada")[0] == 409, "one approval item was used twice")
''')
sub(L, '''    need(call("/budget", "ada", {"amount": 0, "desktop": "plant"})[0] == 200, "admin could not set")
''', '''    budget_to(0)
''')
sub(L, '''        code, out = approve("plant", item, "lena")
        st = state("plant")''', '''        asked = call("/budget", "ada", {"amount": 1000, "desktop": "plant"})[1]["held"]
        code, out = approve("plant", item, "lena")     # the raise is only asked for: still stopped
        call("/decide", "ada", {"id": asked, "decision": "deny", "desktop": "plant"})
        st = state("plant")''')
sub(L, '''        need(call("/budget", "ada", {"amount": 1000, "desktop": "plant"})[0] == 200, "could not raise")
''', '''        budget_to(1000)
''')

T = "tests/test_staging.py"
sub(T, '''    s.set_budget("plant", 0, admin)
''', '''    s.approve(s.set_budget("plant", 0, admin), admin)
''')
sub(T, '''    s.set_budget("plant", 5, admin)
''', '''    s.approve(s.set_budget("plant", 5, admin), admin)
''')
