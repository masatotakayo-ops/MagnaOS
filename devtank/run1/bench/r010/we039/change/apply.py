#!/usr/bin/env python3
"""Usage: apply.py <merged master> (E0053 + E0050 + E0054). Two repairs and their tests; safe to run once.
1. Buzz.record_group: a group made from a plan gets its workspace record, so members can be added.
2. Noca: a paused or interrupted worker holds the job and raises a Decide item."""
import sys
from pathlib import Path
M = Path(sys.argv[1])
def sub(rel, old, new):
    p = M / rel; t = p.read_text()
    assert t.count(old) == 1, "%s: expected once: %r" % (rel, old)
    p.write_text(t.replace(old, new))

N = "aurora_contracts/adapters/noca.py"
sub(N, "        self.open = {}          # gate item id", "        self.stalled = {}       # task_id -> gate item id of a paused or interrupted worker\n        self.open = {}          # gate item id")
sub(N, '        return state["status"]\n\n    def decide(', '''        self._stalled(task_id, state["status"])
        return state["status"]

    def _stalled(self, task_id, status):
        """paused or interrupted: a running job is held and a person decides to go on or stop."""
        f = self.followed[task_id]
        job, asker = f["job"], f["asker"]
        if job.state in ("verifying", "done", "failed", "cancelled"):
            if task_id in self.stalled:
                self._drop_stalled(task_id, "aurora", "withdrawn")
            return
        if status not in ("paused", "interrupted") or job.state not in ("running", "held") or task_id in self.stalled or self._items(task_id):
            return
        why = "the worker is paused" if status == "paused" else "the worker lost its runner"
        item = self.gate.hold(asker, "noca.resume", {"task_id": task_id}, "outside_write", job.desktop, via="noca")
        self.stalled[task_id] = item["id"]
        if job.state == "running":
            job.hold(job.agents[0], why, "outside_write")
        self.ledger.emit("decision.needed", job.agents[0], job.desktop, job=job.id,
                         data={"id": item["id"], "title": "Let the worker carry on", "body": why, "source": "noca"})

    def _drop_stalled(self, task_id, who, outcome):
        item_id, job = self.stalled.pop(task_id), self.followed[task_id]["job"]
        self.gate.drop(item_id)
        self.ledger.emit("decision.done", who, job.desktop, job=job.id, data={"id": item_id, "outcome": outcome})

    def decide(''')
sub(N, '        o = self.open.get(item_id)\n        if o is None:', '''        for task_id, held in list(self.stalled.items()):
            if held == item_id:
                self.gate.may_close(item_id, approver)
                job = self.followed[task_id]["job"]
                perm.check(approver, "outside_write", job.desktop)
                if decision not in ("approve", "deny") or answer is not None:
                    raise perm.Refused("approve or deny")
                if decision == "approve":
                    self._resume(task_id, approver.id)
                    job.release(approver)
                else:
                    self._cli("stop", {"task_id": task_id})
                    job.cancel(approver.id)
                self._drop_stalled(task_id, approver.id, {"approve": "approved", "deny": "denied"}[decision])
                return
        o = self.open.get(item_id)
        if o is None:''')

B = "aurora_contracts/adapters/buzz.py"
sub(B, '    def validate(self, op, args):\n', '''    def record_group(self, members, desktop, plan, data_class="internal"):
        """Call after create_group succeeds and before add_member. The label comes from the same
        inputs as the plan, and a recorded group is never relabelled."""
        made = [a for o, a in plan if o == "create_group"]
        if not made or made[0]["channel"] in self.places:
            raise perm.Refused("nothing new to record")
        private = made[0]["visibility"] != "open"
        label = max(data_class, "internal", key=perm.rank) if private else "open"
        self.places[made[0]["channel"]] = perm.Place(desktop, label, private,
                                                     frozenset(p.id for p, _k in members))

    def validate(self, op, args):
''')

T = "tests/test_adapters.py"
sub(T, '''    for op, args in plan:
        approved(ad, owner, op, "plant", args)
    assert ["channel_type", "stream"]''', '''    for op, args in plan:
        approved(ad, owner, op, "plant", args)
        if op == "create_group":
            ad.record_group([boss, bot], "plant", plan)
    assert ["channel_type", "stream"]''')
p = M / T
p.write_text(p.read_text() + '''

def test_a_recorded_group_keeps_its_label_and_is_never_relabelled(ledger, owner):
    from aurora_contracts.adapters.buzz import plan_group
    ch = "3b241101-e2bb-4255-8caf-4136c566a962"
    mo = perm.Principal("mo", "Member", desktops=frozenset({"plant"}), clearance="confidential")
    members = [(owner, "k1"), (mo, "k2")]
    ad, sent = make(A.Buzz, ledger)
    plan = plan_group(members, "plant", "stream", "Pay", ch, "confidential")
    ad.record_group(members, "plant", plan, "confidential")
    assert ad.places[ch] == perm.Place("plant", "confidential", True, frozenset({"olga", "mo"}))
    with pytest.raises(perm.Refused):
        ad.record_group(members, "plant", plan, "internal")


@pytest.mark.parametrize("status", ["paused", "interrupted"])
@pytest.mark.parametrize("answer", ["approve", "deny"])
def test_a_stalled_noca_worker_is_held_until_a_person_decides(ledger, owner, status, answer):
    from aurora_contracts.job import Job
    sent = []
    def transport(req):
        verb = req["argv"][1]
        sent.append(verb)
        return json.dumps({"ok": True, "data": {"status": status, "steps": [], "plan": [], "requests": []}})
    ad = A.Noca(transport, Gate(), ledger)
    job = Job("t1", "olga", "plant", "p", ("bot",), ("noca",), 1, 9, ledger=ledger)
    ad.follow("t1", job, owner)
    ad.poll("t1")
    ad.poll("t1")
    assert job.state == "held" and set(sent) == {"status"}
    item, = ad.gate.pending
    bot = perm.Principal("bot", "Member", kind="agent", owner="olga", desktops=frozenset({"plant"}))
    with pytest.raises(perm.Refused):
        ad.decide(item, bot, "approve")
    with pytest.raises(perm.Refused):
        ad.gate.approve(item, owner)
    assert set(sent) == {"status"}
    ad.decide(item, owner, answer)
    assert sent[-1] == {"approve": "resume", "deny": "stop"}[answer]
    assert job.state == {"approve": "running", "deny": "cancelled"}[answer] and not ad.gate.pending


def test_a_job_answered_at_the_noca_command_line_then_paused_is_not_stuck(ledger, owner):
    from aurora_contracts.job import Job
    state = {"status": "awaiting_input", "steps": [], "plan": [], "requests": [
        {"id": "r1", "kind": "input", "status": "pending", "payload": {"question": "Which release?"}}]}
    ad = A.Noca(lambda req: json.dumps({"ok": True, "data": state}), Gate(), ledger)
    job = Job("t1", "olga", "plant", "p", ("bot",), ("noca",), 1, 9, ledger=ledger)
    ad.follow("t1", job, owner)
    ad.poll("t1")
    state.update(status="paused", requests=[])
    ad.poll("t1")
    assert job.state == "held" and list(ad.gate.pending) == list(ad.stalled.values()) and len(ad.stalled) == 1
''')
if "\nimport json" not in p.read_text() and "import json" not in p.read_text().split("def ")[0]:
    p.write_text("import json\n" + p.read_text())

p = M / "breaks.py"
p.write_text(p.read_text() + '''BREAKS += [
 ('adapters/noca', 'aurora_contracts/adapters/noca.py', 'self._stalled(task_id, state["status"])', 'pass'),
 ('adapters/noca', 'aurora_contracts/adapters/noca.py', 'if status not in ("paused", "interrupted")', 'if status not in ("paused",)'),
 ('adapters/noca', 'aurora_contracts/adapters/noca.py', 'self._cli("stop", {"task_id": task_id})', 'pass'),
 ('adapters/noca', 'aurora_contracts/adapters/noca.py', 'job.state not in ("running", "held")', 'job.state != "running"'),
 ('adapters/buzz', 'aurora_contracts/adapters/buzz.py', 'if not made or made[0]["channel"] in self.places:', 'if not made:'),
]
''')
