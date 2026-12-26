"""The two workspace effects that are not a component call of their own: setting a desktop's budget and
setting up a group's private Buzz stream. Both are "access" operations of one adapter, so the safety
gate holds them for a person, its yes works once, and no rule may relax it."""
import json, os
from aurora_contracts.adapters.base import Adapter, Op

SERVICE = "aurora-service"
KINDS = {"create_group": 9007, "add_member": 9000}

class Admin(Adapter):
    component = "aurora"
    ops = (
        Op("set_budget", "access", "aurora.set_budget", "Set the budget of this desktop", ("desktop", "amount")),
        Op("setup_group", "access", "aurora.setup_group", "Set up the private group",
           ("channel", "name", "type", "visibility", "members")),
    )

    def build(self, op, args):
        return op.name, args

def group_file(folder):
    return os.path.join(folder, "buzz-group.json")

def make_group(buzz, folder, args, creator):
    """The Buzz calls of one approved set-up, exactly as approved. The group is a private stream."""
    cid = buzz.channel(args["channel"])
    send = buzz.as_signer(creator)
    send({"kind": KINDS["create_group"], "content": "",
          "tags": [["h", args["channel"]], ["name", args["name"]], ["channel_type", args["type"]],
                   ["visibility", args["visibility"]]]})
    agents = {}
    for who, kind in args["members"]:
        role = {"agent": "bot", "service": "admin"}.get(kind, "member")
        req = {"kind": KINDS["add_member"], "content": "",
               "tags": [["h", args["channel"]], ["p", who], ["role", role]]}
        if kind == "agent":
            req["signer"] = SERVICE        # a person's signature is refused for an owner_only agent
            agents[who] = buzz.pubkey(who)
        send(req)
    with open(group_file(folder), "w") as f:
        json.dump({"channel": cid, "type": args["type"], "visibility": args["visibility"], "agents": agents}, f)
