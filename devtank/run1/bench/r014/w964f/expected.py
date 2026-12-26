RUNS = ["admin.action"]   # noca run, recorded after the adapter call
BLOCKED = ["job.created", "decision.needed", "policy.block"]
AT_80 = ["job.created", "decision.needed", "decision.done", "budget.warn", "admin.action",
         "worker.started", "worker.step", "worker.step", "worker.held", "decision.needed",
         "decision.done", "worker.released", "admin.action", "worker.done", "verify.pass"]
