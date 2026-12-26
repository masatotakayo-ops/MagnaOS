"""The manufacturing story on the stand-ins, inside the fence. python3 -B -m aurora_slice.demo [deny]"""
import sys
from aurora_contracts import events, job as jobs, permissions as perm
from aurora_contracts.adapters.noca import NocaBridge
from . import mocks

def story(decision="approve"):
    ledger = events.Ledger(*events.hmac_keys())
    owner = perm.Principal("maya", "Owner", desktops=frozenset({"plant"}))
    with mocks.fence():
        world = mocks.World(ledger)
        job = jobs.Job("J1", owner.id, "plant", "orders", ("nora",), ("noca",), 1.0, 10, ledger=ledger)
        bridge = NocaBridge(world.adapters["noca"], job, owner, "nora")
        bridge._approved("run", owner, query="Tell Hartwell the new date", mode="sequential")
        item = bridge.pull()[0]
        held = job.state
        bridge.decide(item["id"], owner, decision=decision)
        if job.state == "verifying":
            job.check("checker", True, ["worker conclusion: " + job.result])
        world.close()
    return world, job, held, item

if __name__ == "__main__":
    world, job, held, item = story(*sys.argv[1:2])
    print("held: %s | ends: %s | ledger verifies: %s" % (held, job.state, world.ledger.check()))
    print(" > ".join(e["type"] for e in world.ledger.events if e["type"] != "admin.action"))
    print(mocks.text(mocks.report(world.ledger)))
