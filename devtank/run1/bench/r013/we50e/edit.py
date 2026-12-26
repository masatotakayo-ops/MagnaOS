import sys
W = sys.argv[1]
def sub(rel, old, new, n=1):
    p = W + "/" + rel; s = open(p).read()
    assert s.count(old) == n, (rel, old, s.count(old))
    open(p, "w").write(s.replace(old, new))
S = "aurora_contracts/settings.py"
sub(S, 'import json, os\n', 'import json, os\nfrom collections import ChainMap\n')
sub(S, 'SCOPES = ("device"', '''# Rows AURORA adds that the mockup's settings pages do not show; CATALOG stays the mockup's list.
ADDED = {"aur.workerreq": {"key": "aur.workerreq", "label": "Worker's own action requests", "scope": "workspace",
                           "adminOnly": True, "default": "approvable", "lock": None, "type": "str",
                           "owner": "AURORA", "held": "A",
                           "options": ["approvable", "refuse-only", "in-job-scope"]}}
ROWS = ChainMap(CATALOG, ADDED)

SCOPES = ("device"''')
sub(S, 's = CATALOG.get(key)\n    if s is None:', 's = ROWS.get(key)\n    if s is None:')
sub(S, 'return dict(CATALOG[key], lock', 'return dict(ROWS[key], lock')
sub(S, 's = CATALOG.get(key)\n        if s is None:', 's = ROWS.get(key)\n        if s is None:')
sub(S, 's = CATALOG[key]\n        if s["owner"] == "AURORA":', 's = ROWS[key]\n        if s["owner"] == "AURORA":')
sub(S, 'desk = where if CATALOG[key]["scope"] == "desktop" else "workspace"', 'desk = where if ROWS[key]["scope"] == "desktop" else "workspace"')
sub(S, 'if CATALOG[key]["scope"] in PERSONAL and', 'if ROWS[key]["scope"] in PERSONAL and')
sub(S, 'desk = where if CATALOG[key]["scope"] == "desktop" else None', 'desk = where if ROWS[key]["scope"] == "desktop" else None')

C = "aurora_slice/core.py"
sub(C, 'self.decide, self.evidence, self.announced = {}, {}, set()',
       'self.decide, self.evidence, self.announced, self.scope = {}, {}, set(), {}')
sub(C, '"board.announced": sorted(self.board.announced)}', '"board.announced": sorted(self.board.announced),\n            "board.scope": {k: list(v) for k, v in self.board.scope.items()}}')
sub(C, '        bridge = DraftBridge(self.noca, job, p, "yield-analyst")\n',
       '        # the calls this job may let a person approve, frozen and recorded when the job is made\n        self.board.scope[job.id] = json.loads(json.dumps(s.get("scope", [])))\n        bridge = DraftBridge(self.noca, job, p, "yield-analyst")\n')
sub(C, '        except gates.Held as h:\n            self._show(h.item, None, "Worker asks to mail',
       '        except gates.Held as h:\n            h.item.update(for_job=job.id, calls=[{"tool": "mail_send", "args": dict(args)}])\n            self._show(h.item, None, "Worker asks to mail')
sub(C, '''    @operation
    def approve(self, item_id, approver):
        d, job = self._decidable(item_id)
''', '''    def _may_say_yes(self, item_id, d, approver):
        """A worker's own action request (a gate item that lists calls) follows aur.workerreq, read now,
        so a change applies to items already open. Refusing is always open to a person."""
        item = self.gate.pending.get(item_id) or {}
        calls = item.get("calls")
        if not calls:
            return                          # AURORA's own steps, or a question
        perm.signed_in(approver)
        mode = self.settings.get("aur.workerreq", approver)
        if mode == "approvable":
            return
        job_id = item.get("for_job") or d["job"]
        exact = lambda c: json.dumps([c.get("tool"), c.get("args")], sort_keys=True)
        allowed = {exact(c) for c in self.board.scope.get(job_id, [])}
        if mode == "in-job-scope" and all(exact(c) in allowed for c in calls):
            return                          # every call, not just one, is exactly one the job lists
        self.ledger.emit("admin.action", approver.id, d["desktop"], job=job_id,
                         data={"cat": "noca", "act": "approve.refused", "obj": item_id, "src": mode})
        raise perm.Refused("the workspace setting is %s: this worker request can only be refused" % mode)

    @operation
    def approve(self, item_id, approver):
        d, job = self._decidable(item_id)
        self._may_say_yes(item_id, d, approver)
''')
