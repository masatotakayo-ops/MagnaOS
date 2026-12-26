"""The code change of slot 1 on a copy of E0105 (run from the folder that holds master/)."""
def sub(p,a,b):
    s=open(p).read(); assert s.count(a)==1,(p,a); open(p,'w').write(s.replace(a,b))
sub('master/deploy/compose.yaml','      test: ["CMD", "python", "deploy/staging/slice_service.py", "health"]\n',
    '      # A broken Ledger must show in seconds, not after the 36 start-up tries.\n      start_period: 180s\n      retries: 3\n'
    '      test: ["CMD", "python", "deploy/staging/slice_service.py", "health"]\n')
c='master/aurora_slice/core.py'
sub(c,'def operation(fn):','''REFUSED = ("approve.refused", "deny.refused")

def decision_in(text):
    """(verb, match) when the sentence asks to release or refuse a held item, else None."""
    t = " ".join(str(text).split()).rstrip(".!")
    m = re.fullmatch(r"(?:approve (d\\d+)|(?:approve )?(start the worker)|approve the (start|send|request)"
                     r"|(?:approve )?send it to (.+))", t, re.I)
    if m:
        return "approve", m
    m = re.fullmatch(r"(?:deny|refuse|reject|do not send it)(?: (d\\d+))?", t, re.I)
    return ("deny", m) if m else None

def records_refusal(verb):
    """A decision attempt that is turned down leaves one entry in the Ledger, whatever turned it down."""
    def wrap(fn):
        @functools.wraps(fn)
        def run(self, item_id, who):
            start = len(self.ledger.events)
            item = self.board.decide.get(item_id) if isinstance(item_id, str) else None
            try:
                return fn(self, item_id, who)
            except (perm.Refused, BadMove, TypeError):
                if not self._answered(start):
                    self.refused_attempt(verb, item_id, who, item)
                raise
        return run
    return wrap

def operation(fn):''')
sub(c,'''    @operation
    def approve(self, item_id, approver):''','''    def _answered(self, start):
        """Has the Ledger an answer since entry number start: a decision, or a refusal of one?"""
        return any(e["type"] == "decision.done" or (e["type"] == "admin.action" and e["data"].get("act") in REFUSED)
                   for e in self.ledger.events[start:])

    def refused_attempt(self, verb, item_id, who, item=None):
        """Record a refused approve or deny. Only a well formed item number is copied from the caller."""
        obj = item_id if isinstance(item_id, str) and re.fullmatch(r"D\\d{1,9}", item_id) else "unnamed"
        self.ledger.emit("admin.action", getattr(who, "id", None) or "unknown",
                         item["desktop"] if item else self.story["desktop"], job=item["job"] if item else None,
                         data={"cat": "decide", "act": verb + ".refused", "obj": obj})
        self.save_state()

    @operation
    @records_refusal("approve")
    def approve(self, item_id, approver):''')
sub(c,'''            perm.signed_in(approver)
            self.ledger.emit("admin.action", approver.id, d["desktop"], job=d["job"],
                             data={"cat": "noca", "act": "approve.refused", "obj": item_id})
''','''            perm.signed_in(approver)
''')
sub(c,'''    @operation
    def deny(self, item_id, approver):''','''    @operation
    @records_refusal("deny")
    def deny(self, item_id, approver):''')
sub(c,'''    def say(self, text, p, desktop=None):
        perm.signed_in(p)''','''    def say(self, text, p, desktop=None):
        start, asked = len(self.ledger.events), decision_in(text)
        try:
            return self._say(text, p, desktop)
        except (perm.Refused, BadMove):      # also a yes or no that names no item we can find
            if asked and not self._answered(start):
                named = asked[1][1]
                self.refused_attempt(asked[0], named.upper() if named else None, p)
            raise

    def _say(self, text, p, desktop):
        perm.signed_in(p)''')
s=open(c).read()
a=s.index('        m = re.fullmatch(r"(?:approve (d', s.index('    def _say(')); b=s.index('        elif (value := worker_answer.phrase(t)):')
open(c,'w').write(s[:a]+'''        verb, m = decision_in(t) or (None, None)
        if verb == "approve":
            self.approve(self._named(m), p)
        elif verb == "deny":
            self.deny(self._one(m[1]), p)
'''+s[b:])
p='master/deploy/staging/slice_service.py'
sub(p,'''            desktop = asked or next''','''            self.caller = p                      # signed in, so a refusal below has a name
            desktop = asked or next''')
sub(p,'''            who = self._who(asked)
            if who is None:
                return
            p, desktop = who''','''            self.caller = None
            who = self._who(asked)
            if who is None:
                self._turned_away(a, asked)
                return
            p, desktop = who''')
sub(p,'''        def do_GET(self):''','''        def _turned_away(self, a, asked):
            """The door refused a signed-in caller. If they tried to decide, a desktop's Ledger says so."""
            if self.caller is None:
                return
            d = asked if asked in apps else next((x for x in sorted(apps) if x in self.caller.desktops), "plant")
            with locks[d]:
                apps[d].turned_away(self.path, a, self.caller)

        def do_GET(self):''')
sub(c,'''    @operation
    @records_refusal("approve")''','''    def turned_away(self, path, body, who):
        """A door refused a signed-in caller. Record it if what they sent was a yes or a no."""
        said = decision_in(body.get("text", "")) if path == "/say" else None
        verb = body.get("decision") if path == "/decide" else said and said[0]
        if verb not in ("approve", "deny"):
            return
        item = body.get("id") if path == "/decide" else said[1][1] and said[1][1].upper()
        self.refused_attempt(verb, item, who, self.board.decide.get(item) if isinstance(item, str) else None)

    @operation
    @records_refusal("approve")''')
p='master/aurora_slice/server.py'
sub(p,'''            try:
                if p.kind != "person":''','''            self.caller = p
            try:
                if p.kind != "person":''')
sub(p,'''            p = self._who()
            if p is None:
                return
            if self.headers.get("Content-Type") != "application/json":''','''            self.caller = None
            p = self._who()
            if p is None:
                if self.caller is not None:      # signed in and refused: a yes or no is recorded
                    try:
                        app.turned_away(self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"]))), self.caller)
                    except (AttributeError, KeyError, TypeError, ValueError):
                        pass
                return
            if self.headers.get("Content-Type") != "application/json":''')

# ---- detections and designs: E0100's column, plus the rows E0105 added and the new refusal signal
p='master/tools/detections.py'
for old in ('test_slice.py::test_who_may_not_approve','test_slice_carried.py::test_an_approval_is_spent_once',
            'test_r14.py::test_a_dead_jobs_held_effects_cannot_be_released'):
    sub(p,'"%s": R(S+"core.py:Slice.approve")' % old, '"%s": E("admin.action", S+"core.py:Slice.refused_attempt", "admin")' % old)
sub(p,'    "expiry_denies": NEED("decision.expired", "approver")},',
    '    "expiry_denies": NEED("decision.expired", "approver"),\n'
    '    "test_refusals.py::test_every_refused_attempt_leaves_one_entry_and_changes_nothing": E("admin.action", S+"core.py:Slice.refused_attempt", "admin"),\n'
    '    "test_refusals.py::test_a_door_refusal_is_recorded_only_for_a_yes_or_a_no": E("admin.action", S+"core.py:Slice.refused_attempt", "admin")},')
sub(p,' "buzz": {',' "buzz": {"test_staging.py::test_the_group_is_set_up_only_after_one_admin_yes_and_survives_a_restart_while_held": E("decision.needed", S+"core.py:Slice._show", "approver"),\n    ')
sub(p,' "budgets": {',' "budgets": {"test_staging.py::test_eighty_percent_of_a_desktop_budget_warns_in_the_ledger_and_in_decide": E("budget.warn", C+"job.py:Job.spend", "admin"),\n'
    '    "A budget is changed without a yes": E("decision.needed", S+"core.py:Slice._show", "approver"),\n    ')
p='master/tools/make_designs.py'
sub(p,'DETECT[slug][test.replace("todo test_", "")], test))','DETECT[slug].get(mode) or DETECT[slug][test.replace("todo test_", "")], test))')
sub(p,'S+"core.py:Slice.approvable "+C','S+"core.py:Slice.approvable "+S+"core.py:Slice.refused_attempt "+S+"core.py:Slice.turned_away "+C')
sub(p,'''   "An item waits past its undo or expiry time''','''   "A yes or a no is turned down > one approve.refused or deny.refused entry names the caller; nothing else changes > test_refusals.py::test_every_refused_attempt_leaves_one_entry_and_changes_nothing",
   "The front door turns away a signed-in caller who tries to decide > the desktop's Ledger records the refusal > test_refusals.py::test_a_door_refusal_is_recorded_only_for_a_yes_or_a_no",
   "An item waits past its undo or expiry time''')

# E0105 applies a budget in _run_admin, not set_budget
sub('master/tools/detections.py','E("admin.action", S+"core.py:Slice.set_budget", "admin")','E("admin.action", S+"core.py:Slice._run_admin", "admin")')
# two old assertions said a refused attempt leaves nothing behind; it now leaves its refusal
p='master/tests/test_budget.py'
sub(p,'    assert feed(s) == BLOCKED and s.jobs["J1"].state == "queued"\n',
    '    assert feed(s) == BLOCKED + ["admin.action"] and s.jobs["J1"].state == "queued"\n'
    '    assert (s.ledger.feed()[-1]["data"]["act"], s.ledger.feed()[-1]["actor"]) == ("approve.refused", me.id)\n')
sub(p,'    assert "budget" not in str(e.value) and feed(s) == BLOCKED[:2]\n',
    '    assert "budget" not in str(e.value) and feed(s) == BLOCKED[:2] + ["admin.action"]\n')

# live: on the running stack the Ledgers hold one refusal for every refused try
p='master/deploy/staging/gate_check.py'
sub(p,'check("Buzz group set-up is held and runs on one admin yes", group)\n','''def refusals():
    """(actor, act, obj) of every refused decision in both signed Ledgers."""
    return [(e["actor"], e["data"]["act"], e["data"]["obj"]) for d in STORY for e in entries(d)
            if e["type"] == "admin.action" and e["data"].get("act") in core.REFUSED]

def all_on_record():
    want = tally["refused"] + tally["accepted"]        # every accept() also tries its spent yes again
    got = len(refusals()) - already
    need(got == want, ("refused tries", want, "Ledger entries", got))
    before, open_items = len(entries("plant")), state("plant")["open"]
    need(decide("plant", "D999", "pete", "approve") == 403, "the other desktop got in")
    need(call("/say", "pete", {"text": "deny D999", "desktop": "plant"})[0] == 403, "the other desktop got in")
    new = [e for e in entries("plant")[before:] if e["type"] == "admin.action"]
    need([(e["data"]["act"], e["data"]["obj"]) for e in new] == [("approve.refused", "D999"), ("deny.refused", "D999")]
         and len({e["actor"] for e in new}) == 1 and all(e.get("sig") for e in new), new)
    need(state("plant")["open"] == open_items and state("plant")["chain_ok"], "something moved")
    return "%d refused tries, %d entries; 2 more turned away at the door, both signed and named" % (want, got)

already = len(refusals())
check("Buzz group set-up is held and runs on one admin yes", group)
''')
sub(p,'print("COUNT refused=','check("every refused approve and deny is in a signed Ledger", all_on_record)\nprint("COUNT refused=')

# E0100's section 5b in the design document (patch.py does not carry it)
import os
theirs = open(os.path.abspath('../../r018/wb4c6/master/tools/make_design_doc.py')).read()
block = theirs[theirs.index('def detected():'):theirs.index('"`python3 -B ../fire.py`')]
tail = theirs[theirs.index('"`python3 -B ../fire.py`'):]
tail = tail[:tail.index('fired["traced"]), ""]') + len('fired["traced"]), ""]')]
p = 'master/tools/make_design_doc.py'
s = open(p).read()
ours = block + tail + "\n"
mark = [l for l in theirs[theirs.index('fired["traced"]), ""]'):].split("\n")[1:] if l.strip()][0]
assert s.count(mark) == 1, mark
s = s.replace(mark, ours + mark)
if "\nimport json" not in s and "import json" not in s.split("\n\n")[0]:
    s = s.replace("import ", "import json, ", 1)
open(p, 'w').write(s)
