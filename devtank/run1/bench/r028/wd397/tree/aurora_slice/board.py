"""What the Work, Decide, and Ledger screens show: one read of one engine. It changes nothing.

Every value here comes from the engine: the jobs, the open holds, and the signed Ledger entries.
The caller holds the engine's lock and has already signed in the person for this desktop."""
from aurora_contracts import permissions as perm
from aurora_contracts.events import _body
from .ledger import STATE

CHECKED = {}        # ledger folder -> (entries checked, hash of the last one, verdict)
LAST = 60           # Ledger entries shown, newest first

def chain_ok(ledger):
    """Each entry's signature and link is checked once, when it is new. The full check of the whole
    record stays where it was: at start, in the health check, and on GET /state."""
    n, last, ok = CHECKED.get(ledger.folder, (0, "", True))
    if n > len(ledger.events) or (n and ledger._hash(ledger.events[n - 1]) != last):
        n, last, ok = 0, "", False             # the record got shorter or an old entry changed
    for i in range(n, len(ledger.events)):
        e = ledger.events[i]
        ok = ok and e["seq"] == i and e["prev"] == last and ledger.verify(e["actor"], _body(e), e["sig"])
        last = ledger._hash(e)
    CHECKED[ledger.folder] = (len(ledger.events), last, ok)
    return ok

def board(app, desktop=None, after=-1, person=None):
    """desktop: the one the caller asked for; None for the single test server."""
    jobs = []
    for jid, job in app.jobs.items():
        plan = app.plan[jid]
        answer = plan.get("kind") == "answer"
        jobs.append({"id": jid, "text": plan["text"], "asker": plan["asker"]["id"], "state": job.state,
                     "kind": "answer" if answer else "work", "answer": job.result if answer else "",
                     "spent": job.spent_money, "cap": job.budget_money, "evidence": list(job.evidence),
                     "open": [i for i, d in app.board.decide.items() if d["job"] == jid]})
    holds = [{"id": i, "job": d["job"], "title": d["title"], "body": d["body"], "owner": d["owner"],
              "effect": d["effect"], "approvable": app.approvable(i), "warning": d.get("warning", ""),
              # what THIS person may do with it, by the same two rules the door applies; nobody named: nothing
              "may_approve": bool(app.approvable(i) and perm.may_approve(person, d["owner"], d["effect"], d["desktop"])),
              "may_refuse": bool(perm.may_refuse(person, d["owner"], d["effect"], d["desktop"]))}
             for i, d in app.board.decide.items()]
    mine = [e for e in app.ledger.events
            if e["type"] != STATE and (desktop is None or e["desktop"] in (desktop, "workspace"))]
    where = desktop or app.story["desktop"]
    entries = [{"seq": e["seq"], "type": e["type"], "actor": e["actor"], "job": e["job"],
                "note": str(e["data"].get("act") or e["data"].get("outcome") or e["data"].get("title")
                            or e["data"].get("rule") or "")[:120]} for e in reversed(mine[-LAST:])]
    decided = [{"id": e["data"]["id"], "outcome": e["data"]["outcome"], "by": e["data"]["by"], "job": e["job"]}
               for e in reversed(mine) if e["type"] == "decision.done"][:8]
    return {"desktop": where, "events": [e for e in app.ledger.feed()
                                         if e["seq"] > after and (desktop is None or e["desktop"] in (desktop, "workspace"))],
            "jobs": jobs, "decide": holds, "decided": decided, "entries": entries,
            "total": len(mine), "head": app.ledger.head(), "chain_ok": chain_ok(app.ledger),
            "budget": {"spent": sum(j.spent_money for j in app.jobs.values()),
                       "limit": app.caps.get(where, app.story.get("desktop_budget", app.story.get("budget")))}}
