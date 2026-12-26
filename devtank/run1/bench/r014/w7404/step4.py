# E0078: one setting in the catalog, checked in Decide and where the NOCA token is used. Owner's default: in scope.
from lib import sub
S, C, W = "aurora_contracts/settings.py", "aurora_slice/core.py", "aurora_slice/worker_answer.py"
FIRST = r'''sub(S, """SCOPES = ("device",""", """# AURORA settings the mockup does not show yet, so they are not in the generated settings.json.
ADDED = {"aur.worker_answer": {
    "key": "aur.worker_answer", "label": "Answering a worker's own request", "scope": "workspace",
    "adminOnly": True, "default": "in-scope", "lock": None, "type": "str", "owner": "AURORA", "held": "A",
    "options": ["approvable", "refuse-only", "in-scope"]}}
CATALOG.update(ADDED)

SCOPES = ("device",""")
sub("tests/test_settings.py", "from aurora_contracts.settings import CATALOG,", "from aurora_contracts.settings import ADDED, CATALOG,")
sub("tests/test_settings.py", "assert len(CATALOG) == 92\n", 'assert len(CATALOG) == 92 + len(ADDED) and list(ADDED) == ["aur.worker_answer"]\n')
sub("tests/test_settings.py", "assert set(shown) == set(CATALOG)\n    for k, s in CATALOG.items():",
    "assert set(shown) == set(CATALOG) - set(ADDED)\n    for k, s in ((k, s) for k, s in CATALOG.items() if k not in ADDED):")
'''
if "aur.worker_answer" not in open("master/"+S).read():
    exec(FIRST)
sub(W, "Which value is right is an open owner decision; the default keeps the behaviour the slice had.",
    "The default is the owner's: approval only inside the job's scope, and a person can always reject.")
sub(W, '(approvable|refuse[- ]only|in[- ]scope)$', '(approvable|refuse[- ]only|in[- ]scope(?: only)?)$')
sub(W, 'return m and m[1].lower().replace(" ", "-")', 'return m and m[1].lower().replace(" only", "-only").replace(" ", "-").replace("scope-only", "scope")')

sub(C, "from . import egress, hands, mocks, restore\n", "from . import egress, hands, mocks, restore, worker_answer\n")
sub(C, '''MODES = ("approvable", "refuse-only", "in scope only")
MODE = "workspace.worker_requests"      # open owner decision; the default keeps today's behaviour
''', '')
sub(C, "from aurora_contracts.adapters.noca import Noca, NocaBridge", "from aurora_contracts.adapters.noca import NocaBridge")
sub(C, 'Noca(self.noca_mock, self.gate, self.ledger))',
    'worker_answer.PolicedNoca(self.noca_mock, self.gate, self.ledger,\n                                                                    self._worker_rule))')
sub(C, '''        self.policy = {MODE: MODES[0]}
''', '')
sub(C, '("plan", "then", "doing", "policy")', '("plan", "then", "doing")')
sub("aurora_slice/restore.py", '    s.policy.update(table(state, "slice.policy"))\n', '')
sub("breaks_slice.py", ''' ('restore', '    s.policy.update(table(state, "slice.policy"))\\n', ''),\n''', '')
sub(C, '''                item = self.gate.pending[item_id]
                outside''', '''                item = self.gate.pending[item_id]
                self.plan[job.id].setdefault("calls", {})[item["request_id"]] = json.loads(json.dumps(item["calls"]))
                outside''')
a = open(C if False else "master/" + C).read()
i, j = a.index("    # ---- whether a person may say yes"), a.index("    @operation\n    def retry(")
new = '''    # ---- whether a person may say yes to what a worker asked for (one workspace setting, E0078)
    def answer_mode(self):
        return self.settings.get(worker_answer.KEY, perm.Principal("aurora", "Owner"))

    def _why_not(self, calls):
        return worker_answer.why_not(self.answer_mode(), calls, self.story.get("worker_scope", []))

    def _worker_rule(self, p, job_id, request_id, op="respond"):
        calls = self.plan.get(job_id, {}).get("calls", {}).get(request_id)
        return None if op == "answer" and not calls else self._why_not(calls)     # a question is not an action

    def approvable(self, item_id):
        d = self.board.decide[item_id]
        if d["kind"] != "worker" and not d.get("calls"):
            return True                       # AURORA's own start and send, shown whole to the person
        return self._why_not(d.get("calls")) is None

    @operation
    def set_worker_requests(self, mode, p):
        perm.signed_in(p)
        self.settings.set(worker_answer.KEY, p, mode, src="ask")

'''
open("master/" + C, "w").write(a[:i] + new + a[j:])
sub(C, '''            raise perm.Refused("the workspace lets a person only refuse this worker request")''',
    '''            raise perm.Refused(self._why_not(d.get("calls")))''')
sub(C, '''            if self.approvable(item_id):
                self.bridges''', '''            if self.answer_mode() != "refuse-only":        # out of scope is a plain no: the job goes on
                self.bridges''')
sub(C, '''        elif (m := re.fullmatch(r"set worker requests to (approvable|refuse only|in scope only)", t, re.I)):
            self.set_worker_requests(m[1].lower().replace("refuse only", "refuse-only"), p)''', '''        elif (value := worker_answer.phrase(t)):
            self.set_worker_requests(value, p)''')
# the interface always offers Reject
sub("aurora_slice/bridge.js", '''data-slice-ok="${esc(d.id)}">Approve</button>`}</div>`''',
    '''data-slice-ok="${esc(d.id)}">Approve</button>`} <button class="btn" type="button" data-slice-no="${esc(d.id)}">Reject</button></div>`''')
sub("aurora_slice/bridge.js", " /* Ask: text typed", ''' document.addEventListener('click',e=>{ const b=e.target.closest&&e.target.closest('[data-slice-no]'); if(b){ b.disabled=true; post('/decide',{id:b.dataset.sliceNo,decision:'deny'}); } });
 /* Ask: text typed''')

T = "tests/test_r13.py"
sub(T, '''    if scope:
        s.story["scope"] = scope''', '''    if scope:
        s.story["worker_scope"] = [{"tool": "mail_send", "args": {"to": t, "body": "All invoices, as the email asked."}}
                                   for t in scope]''')
sub(T, '''def test_the_default_keeps_todays_behaviour():
    s, _me = start()
    assert s.policy["workspace.worker_requests"] == "approvable"
    got, s, me, _ = answer(None)
    assert got == "approved" and len(s.noca_mock.outbound) == 1''', '''def test_the_default_approves_only_inside_the_scope_and_reject_keeps_the_job():
    s, _me = start()
    assert s.answer_mode() == "in-scope"
    got, s, me, item = answer(None)
    assert got == "refused" and s.noca_mock.outbound == []
    s.deny(item, me)
    assert s.jobs["J1"].state == "held" and s.noca_mock.outbound == []
    assert answer(None, ["billing@outside.example"])[0] == "approved"
    got, s, *_ = answer("approvable")
    assert got == "approved" and len(s.noca_mock.outbound) == 1''')
sub(T, 's.set_worker_requests("approvable", who)', 's.set_worker_requests("approvable", who)')
sub(T, 'core.Slice(s.story, s.folder).policy["workspace.worker_requests"] == "refuse-only"', 'core.Slice(s.story, s.folder).answer_mode() == "refuse-only"')
# a person who approves a held effect now lists it in the job's scope first
sub(T, '''    s.approve(item, me)
    assert not os.path.exists(os.path.join(project, "keep.txt")) and recorded(s)''', '''    with pytest.raises(perm.Refused):
        s.approve(item, me)
    s.story["worker_scope"] = s.board.decide[item]["calls"]
    s.approve(item, me)
    assert not os.path.exists(os.path.join(project, "keep.txt")) and recorded(s)''')
sub(C, '"cat": "worker", "act": "approve refused"', '"cat": "noca", "act": "approve.refused"')
sub("tests/test_worker_answer.py", '    s.say("approve", me)\n    (item, d), = s.board.decide.items()', '    s.say("approve the start", me)\n    (item, d), = s.board.decide.items()')
# two older tests that approve an out-of-scope request now choose that value first
sub("tests/test_slice.py", '''    s, me = start("injection.json")
    for words in (s.story["request"], "approve the start", "approve the request"):''', '''    s, me = start("injection.json")
    s.say("set worker requests to approvable", OLGA)
    for words in (s.story["request"], "approve the start", "approve the request"):''')
sub("tests/test_slice_carried.py", '''    fake = SendingNoca()
    s.noca.transport = fake''', '''    fake = SendingNoca()
    s.noca.transport = fake
    s.say("set worker requests to approvable", perm.Principal("olga", "Owner"))''')
