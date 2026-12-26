"""Every edit of E0107, in one place:  python3 edit.py   (run once, on a fresh copy of r019/w13f5/master in master/)."""
import os, shutil
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "master")

def sub(path, old, new, count=1):
    p = os.path.join(M, path)
    t = open(p).read()
    assert t.count(old) == count, (path, old, t.count(old))
    open(p, "w").write(t.replace(old, new))

def take(entry, path):
    shutil.copy(os.path.join(R, "r019", entry, "master", path), os.path.join(M, path))

C = "aurora_slice/core.py"
# ---- E0106: every refused approve or deny is one signed policy.block
sub(C, "def operation(fn):\n", '''def refusals_recorded(act):
    """A try to approve or deny that is refused becomes one signed policy.block entry. A refusal that
    already has its entry (budget, worker rule), or comes after the answer was taken, gets no second one."""
    def wrap(fn):
        @functools.wraps(fn)
        def run(self, item_id, approver):
            seen = len(self.ledger.events)
            try:
                return fn(self, item_id, approver)
            except (perm.Refused, BadMove) as why:
                told = any(e["type"] in ("policy.block", "decision.done")
                           or e["type"] == "admin.action" and e["data"].get("act") == "approve.refused"
                           for e in self.ledger.events[seen:])
                if not told:
                    self.refused_try(act, item_id, approver, why)
                raise
        return run
    return wrap

def operation(fn):
''')
for act in ("approve", "deny"):
    sub(C, "    @operation\n    def %s(self, item_id, approver):\n" % act,
        '''    @operation
    @refusals_recorded("%s")
    def %s(self, item_id, approver):
''' % (act, act))
sub(C, "    @operation\n    @refusals_recorded(\"approve\")\n", '''    def refused_try(self, act, item_id, who, why):
        """Only a signed-in caller is recorded: an unsigned one has no name to sign for."""
        if not isinstance(who, perm.Principal) or not who.authenticated:
            return
        item = str(item_id)[:40]
        d = self.board.decide.get(item, {})
        self.ledger.emit("policy.block", who.id, d.get("desktop", self.story["desktop"]), job=d.get("job"),
                         data={"id": item, "rule": "%s refused: %s" % (act, str(why)[:200])})

    @operation
    @refusals_recorded("approve")
''')
sub(C, "    def say(self, text, p, desktop=None):\n", '''    def _spoken(self, act, name, p):
        try:
            return name()
        except perm.Refused as why:
            self.refused_try(act, "unnamed", p, why)
            raise

    def say(self, text, p, desktop=None):
''')
sub(C, "self.approve(self._named(m), p)", 'self.approve(self._spoken("approve", lambda: self._named(m), p), p)')
sub(C, "self.deny(self._one(m[1]), p)", 'self.deny(self._spoken("deny", lambda: self._one(m[1]), p), p)')

# ---- E0109 on top of E0107's outage handling: read back inside the hold path, restart during an outage
sub(C, "            self._run(i, resumed=True)\n", '''            try:
                self._run(i, resumed=True)
            except OSError:          # Buzz is away: held again with a Decide item, so go on starting
                if i in self.doing:
                    raise
''')
sub(C, '''    def _hold_send_again(self, job, key, x, args):
        self.gate._approved.pop(x["token"], None)        # an unused yes does not stay usable
        del self.doing[key]
        if job.state == "running":
            self._propose(job.id, args["text"])          # a new Decide item
''', '''    def _hold_send_again(self, job, key, x, args):
        self.gate._approved.pop(x["token"], None)        # an unused yes does not stay usable
        if job.state != "running":
            return                                       # the next start finishes what is left
        del self.doing[key]
        self.ledger.emit("admin.action", "aurora", job.desktop, job=job.id,
                         data={"cat": "buzz", "act": "send failed", "obj": self.channel})
        self._propose(job.id, args["text"])              # a new Decide item
        for d in self.board.decide.values():
            if d["job"] == job.id and d["kind"] == "send":
                d["note"] = "Buzz did not answer. Nothing is lost. Approve to try again."
''')
a = open(os.path.join(M, C)).read()
i, j = a.index("        try:\n            seen = adapter.call(agent, \"read_group\""), a.index("    # ---- whether a person may say yes")
new = '''        try:
            seen = adapter.call(agent, "read_group", job.desktop, {"channel": self.channel})
            if x.get("before") is None:
                # kept with the job, not the yes: a send that landed but was not answered is not sent twice
                x["before"] = self.plan[job.id].setdefault("before", [e["id"] for e in seen])
                self.ledger.commit("aurora", "before the send")
            sent = any(e["id"] not in x["before"] and e["pubkey"] == agent.id and
                       gates.digest("buzz.post", {"channel": self.channel, "text": e["content"]}) == approved
                       for e in seen)
            if not sent and job.state == "running":
                self._regrant(x)
                adapter.call(agent, "post", job.desktop, args, approval=x["token"], data_class="internal")
            try:                                 # read before the job leaves "running", so it can be held
                back = self._read_back(job)
            except OSError:
                adapter.call(agent, "read_group", job.desktop, {"channel": self.channel})   # away: raises
                try:
                    back = self._read_back(job)
                except OSError:
                    back = []        # Buzz answers, the checker still cannot read: a failed check (E0073)
        except OSError:                          # refused, or the relay is not there
            self._hold_send_again(job, key, x, args)
            raise
        self.gate._approved.pop(x["token"], None)
        if job.state == "running":
            job.submit(job.agents[0], args["text"])
        job.result = args["text"]
        self.verify(job.id, approved, set(x["before"]), back)

'''
open(os.path.join(M, C), "w").write(a[:i] + new + a[j:])
a = open(os.path.join(M, C)).read()
i = a.index("    def verify(self, job_id, approved_digest, before):")
j = a.index("        new = [e for e in seen if", i)
new = '''    def _read_back(self, job):
        """The group as the checker, never the job's own agent, sees it."""
        checker = perm.Principal("checker", "Member", kind="agent", owner=job.asked_by,
                                 desktops=frozenset({job.desktop}))
        return self.buzz(checker).call(checker, "read_group", job.desktop, {"channel": self.channel})

    def verify(self, job_id, approved_digest, before, seen=None):
        """Read the group back. Pass only if one new message of this agent is exactly what was approved
        and says what the source file says. The checker reads the file itself, not the worker's copy."""
        job = self.jobs[job_id]
        agent = self.agent_of(job)
        if seen is None:
            try:    # evidence that cannot be read is a failed check, never a crash that strands the job (E0073)
                seen = self._read_back(job)
            except OSError:
                seen = []
'''
open(os.path.join(M, C), "w").write(a[:i] + new + a[j:])
sub("aurora_slice/buzz_live.py", "import base64, hashlib, json,", "import base64, hashlib, http.client, json,")
sub("aurora_slice/buzz_live.py", '''            return e.code, e.read().decode(errors="replace")
''', '''            return e.code, e.read().decode(errors="replace")
        except (OSError, http.client.HTTPException, ValueError) as e:     # down, hung, or cut off mid answer
            raise ConnectionError("Buzz did not answer: %s" % e) from e
''')
sub("aurora_slice/mocks.py", 'if self.down and "query" not in req:', "if self.down:")
shutil.copy(os.path.join(R, "r019/wbc9b/master/tests/test_outage.py"), M + "/tests/test_outage.py")
sub("tests/test_outage.py", '"Buzz did not answer" in only_item(s)["title"]', '"Buzz did not answer" in only_item(s)["note"]', 2)
take("w609e", "tests/test_refusals.py")
take("w609e", "deploy/staging/refusal_check.py")

# ---- E0110: meeting.join from LiveKit's signed webhook
for f in ("aurora_slice/meeting.py", "deploy/staging/meeting_check.py", "deploy/join_live.py", "deploy/join.js",
          "tests/test_meeting_hook.py"):
    take("wd1c5", f)
sub("deploy/compose.yaml", '''      LIVEKIT_KEYS: "aurora: ${LIVEKIT_SECRET:?run deploy/up.sh}"
    healthcheck:''', '''      LIVEKIT_KEYS: "aurora: ${LIVEKIT_SECRET:?run deploy/up.sh}"
      # LiveKit reports joins to the slice, signed with the same key.
      LIVEKIT_CONFIG: "webhook: {api_key: aurora, urls: ['http://slice:8765/meeting/hook']}"
    healthcheck:''')
sub("deploy/compose.yaml", '''      retries: 3
      test: ["CMD", "python", "deploy/staging/slice_service.py"''', '''      retries: 3
      # the check verifies every signature in plain Python, about 3 ms an entry
      timeout: 30s
      test: ["CMD", "python", "deploy/staging/slice_service.py"''')
S = "deploy/staging/slice_service.py"
sub(S, "        def do_GET(self):\n", '''        def _record_outsider(self, a, asked):
            """A signed-in caller turned away from another desktop's Decide: that desktop's Ledger says so.
            Runs BEFORE the 403 goes out, so the entry is on disk when the caller has the answer."""
            act = a.get("decision") if self.path == "/decide" else None
            if self.path == "/say":
                t = str(a.get("text", "")).strip().lower()
                act = next((v for k, v in (("approve", "approve"), ("deny", "deny"), ("refuse", "deny"),
                                           ("reject", "deny"), ("do not send", "deny")) if t.startswith(k)), None)
            if act not in ("approve", "deny") or asked is None or not (asked in boards.apps or asked in boards.saved()):
                return
            if self.headers.get("Host", "").split(":")[0] not in HOSTS:
                return
            scheme, _, tok = self.headers.get("Authorization", "").partition(" ")
            try:
                p = identity.authenticate(tok if scheme == "Bearer" else "", keys,
                                          keycloak.ISSUER, keycloak.AUDIENCE, time.time())
            except perm.Refused:
                return                                  # no name to sign for
            try:
                desktops.resolve(p, asked, known=tuple(boards.apps))
            except perm.Refused as why:
                app, lock = boards.get(asked)
                with lock:
                    app.refused_try(act, a.get("id", "unnamed"), p, why)
                    app.save_state()

        def _meeting_hook(self):
            """LiveKit's door: no person signs in here, the meeting server's signature does."""
            size = int(self.headers.get("Content-Length") or 0)
            if not 0 < size <= 65536:
                return self._json(400, {"error": "bad size"})
            key, _, secret = os.environ["LIVEKIT_KEYS"].partition(":")
            try:
                got = meeting.hook(key.strip(), secret.strip(), self.headers.get("Authorization", ""),
                                   self.rfile.read(size))
            except perm.Refused as e:
                return self._json(401, {"error": str(e)})
            except (ValueError, KeyError, TypeError):
                return self._json(400, {"error": "not a meeting event"})
            if got is None or not (got[0] in boards.apps or got[0] in boards.saved()):
                return self._json(200, {"recorded": False})
            app, lock = boards.get(got[0])
            with lock:
                new = meeting.joined(app.ledger, *got)
                app.save_state()
            self._json(200, {"recorded": new})

        def do_GET(self):
''')
sub(S, "        def do_POST(self):\n", '''        def do_POST(self):
            if self.path == "/meeting/hook":
                return self._meeting_hook()
''')
sub(S, "            who = self._who(asked)\n", '''            self._record_outsider(a, asked)
            who = self._who(asked)
''')
sub("deploy/smoke.sh", "for f in gate_check.py up_check.py live_check.py; do",
    "for f in gate_check.py refusal_check.py up_check.py live_check.py meeting_check.py; do")

# E0106: a refused try by the wrong person now shows in the feed (one signed refusal)
take("w609e", "tests/test_budget.py")

# ---- design: failure rows, detections, open points, stand-in line
D = "tools/make_designs.py"
sub(D, '["The wrong person approves > refused, the item stays > test_slice.py::test_who_may_not_approve",',
 '''["The wrong person approves > refused, the item stays, and the try is one signed policy.block entry > test_slice.py::test_who_may_not_approve",
   "A refused try leaves no trace > every refused approve and deny is one signed policy.block entry naming the person > test_refusals.py::test_every_refused_try_is_one_signed_entry",
   "A signed-in person floods refused tries > no limit today: each try is a kept entry and the health check slows with the Ledger (open decision) > refusal_flood",''')
sub(D, '''test_staging.py::test_the_group_is_set_up_only_after_one_admin_yes_and_survives_a_restart_while_held",
   "The relay''', '''test_staging.py::test_the_group_is_set_up_only_after_one_admin_yes_and_survives_a_restart_while_held",
   "Buzz is down when a held send is approved > held again with a new Decide item and a Ledger entry, the caller gets 503, sent once after a later yes > test_outage.py::test_buzz_down_holds_the_send_again_and_it_goes_out_once",
   "The relay stores the message but its reply or the read back is lost > held again; the next yes finds the message and does not post it twice > test_outage.py::test_a_lost_reply_never_posts_twice",
   "The slice restarts during the outage with an approved send > it starts, holds the send again, and waits for a yes > test_outage.py::test_a_restart_during_the_outage_starts_and_holds_the_send",
   "The relay''')
sub(D, '''> consent_before_record"], 700,''', '''> consent_before_record",
   "Someone else posts a join to AURORA > the signature is checked and nothing is written > test_meeting_hook.py::test_what_livekit_did_not_sign_is_refused",
   "LiveKit delivers one join twice > one Ledger entry > test_meeting_hook.py::test_one_entry_per_join_also_after_a_restart",
   "AURORA is down when an agent joins > LiveKit retries, then drops it: the join is missing from the Ledger > join_lost_while_down"], 700,''')
sub(D, '''live="An agent joins livekit-server v1.14.1 with its own token (deploy/smoke.sh); media is not sent.", extra=" "+S+"meeting.py:agent_token")''',
 '''live="An agent joins livekit-server v1.14.1 with its own token (deploy/smoke.sh); a media connection from Chromium writes meeting.join (deploy/join_live.py).", extra=" "+S+"meeting.py:agent_token "+S+"meeting.py:hook "+S+"meeting.py:joined")''')
T = "tools/detections.py"
with open(os.path.join(M, T), "a") as f:
    f.write('''
# round 20: signed refusals, the outage rows, and the meeting webhook
for _t in ("test_slice.py::test_who_may_not_approve", "test_refusals.py::test_every_refused_try_is_one_signed_entry"):
    D["decide"][_t] = E("policy.block", S+"core.py:Slice.refused_try", "admin")
D["decide"]["refusal_flood"] = NEED("ledger.refusals_flooding", "admin")
for _t in ("buzz_down_holds_the_send_again_and_it_goes_out_once", "a_lost_reply_never_posts_twice",
           "a_restart_during_the_outage_starts_and_holds_the_send"):
    D["buzz"]["test_outage.py::test_" + _t] = E("admin.action", S+"core.py:Slice._hold_send_again", "admin")
D["livekit"]["test_meeting_hook.py::test_what_livekit_did_not_sign_is_refused"] = R(S+"meeting.py:hook")
D["livekit"]["test_meeting_hook.py::test_one_entry_per_join_also_after_a_restart"] = NEED("meeting.duplicate_ignored")
D["livekit"]["join_lost_while_down"] = NEED("meeting.join_missed")
''')
sub("tools/design_head.md", '''Refused approval tries leave no
  Ledger entry, and a LiveKit join is not an event yet. A person''', '''Every refused approve or deny by
  a signed-in person is one signed policy.block entry, with no rate limit yet (owner decision: how many
  refusals a minute are kept one by one before they are counted into one entry. It is needed: on the
  live stack one Viewer made 12 to 17 kept entries a second, 410 bytes each, and the health check went from
  5.4 s at 559 entries to 10.0 to 12.5 s at about 2,000; at that slope it passes its 30 s limit after some
  thousands of tries, which is an estimate and was not run). An agent's media join is
  one meeting.join entry from LiveKit's signed webhook; people's joins and meeting.end are not recorded, and
  a join while the slice is down past LiveKit's retries is lost. A person''')
sub("deploy/STANDINS.md", "aurora_slice/meeting.py:agent_token (join token only)",
    "aurora_slice/meeting.py:agent_token (join token) and hook, joined (meeting.join on the LiveKit webhook)")

# ---- live outage check: also restart the slice while Buzz is stopped (E0109's case, on the real stack)
sub("deploy/outage_check.sh", '''run down; rc=$?
''', '''run down; rc=$?
$C restart slice >/dev/null 2>&1 || exit 1
left=180
until $C exec -T slice python -c 'import urllib.request,urllib.error,sys
try: urllib.request.urlopen("http://127.0.0.1:8765/state", timeout=4)
except urllib.error.HTTPError as e: sys.exit(e.code != 401)
sys.exit(1)' >/dev/null 2>&1; do
  sleep 2; left=$((left-2)); [ "$left" -gt 0 ] || { echo "FAIL  the slice did not start while Buzz was stopped"; exit 1; }
done
echo "slice restarted while buzz is stopped"
run down || rc=1
''')
