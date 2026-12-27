"""What the Work, Decide, and Ledger screens show for one desktop. Read from the engine, never made up."""

def of(app, desktop):
    held = {d["job"] for d in app.board.decide.values()}
    work = []
    for jid, job in app.jobs.items():
        plan = app.plan[jid]
        work.append({"id": jid, "kind": plan.get("kind", "send"), "text": plan["text"], "by": plan["asker"]["id"],
                     "state": job.state, "held": jid in held, "spent": job.spent_money, "cap": job.budget_money,
                     "evidence": list(job.evidence), "result": job.result if plan.get("kind") == "answer" else ""})
    return {"work": work, "decide": {i: dict(d) for i, d in app.board.decide.items()}, "budget": {"spent": sum(j.spent_money for j in app.jobs.values()),
            "limit": app.caps.get(desktop, app.story.get("desktop_budget", app.story.get("budget")))}}
