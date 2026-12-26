"""Buzz: unsigned Nostr events; the caller signs with the person's or agent's key."""
import uuid
from .. import permissions as perm
from .base import Adapter, Op

MAX_DM_PEOPLE = 9                  # Buzz counts people including the sender; agents do not count
SERVICE = "aurora-service"         # recorded owner of every agent; owner_only, so only it adds them

def plan_group(members, desktop, shape="stream", name="", channel="", data_class="internal", now=0.0):
    """Map one AURORA group or chat to the Buzz calls that make it. members: (Principal, pubkey)
    pairs, the caller first. Returns [(operation, args)]; raises Refused before anything is sent."""
    if shape not in ("stream", "forum", "direct"):
        raise perm.Refused("an AURORA group is a stream, a forum, or a direct chat")
    keys = [k for _p, k in members]
    if len(members) < 2 or len(set(keys)) != len(keys) or members[0][0].kind != "person":
        raise perm.Refused("a group is a person plus at least one other, each listed once")
    for p, _k in members:
        perm.check(p, "read", desktop, data_class=data_class, now=now)
    agents = sum(p.kind == "agent" for p, _k in members)
    # A DM takes at most 9 people, and Buzz refuses an owner_only agent in a DM of three or more
    # that anyone but its owner opens. Either case becomes a private stream instead.
    if shape == "direct":
        if len(members) - agents <= MAX_DM_PEOPLE and (not agents or len(members) == 2):
            return [("open_dm", {"others": keys[1:]})]
        shape = "stream"
        data_class = max(data_class, "internal", key=perm.rank)
    caller = members[0][0]
    perm.check(caller, "access", desktop, data_class=data_class, now=now)  # no half-made group
    uuid.UUID(channel)
    plan = [("create_group", {"name": name or "chat", "type": shape, "channel": channel,
                              "visibility": "open" if data_class == "open" else "private",
                              "label": data_class})]
    if agents:
        plan.append(("add_member", {"channel": channel, "pubkey": SERVICE, "member_kind": "service"}))
    plan += [("add_member", {"channel": channel, "pubkey": k, "member_kind": p.kind}) for p, k in members[1:]]
    return plan

class Buzz(Adapter):
    component = "buzz"
    place_param = "channel"
    ops = (
        Op("read_group", "read", "buzz.query", "Show what was said in that group", ("channel",)),
        Op("post", "send", "buzz.stream_message", "Send this to the group", ("channel", "text")),
        Op("react", "send", "buzz.reaction", "React to that message", ("channel", "event", "emoji")),
        Op("create_group", "write", "buzz.create_group", "Start a group", ("name", "type"), ("channel", "visibility", "label")),
        Op("add_member", "access", "buzz.put_user", "Add them to the group", ("channel", "pubkey", "member_kind")),
        Op("open_dm", "write", "buzz.dm_open", "Message these people", ("others",)),
        Op("canvas", "write", "buzz.canvas", "Update the canvas", ("channel", "text")),
    )
    KINDS = {"post": 9, "react": 7, "create_group": 9007, "add_member": 9000, "open_dm": 41010, "canvas": 40100}

    def __init__(self, transport, gate, ledger, places=None, people=None):
        super().__init__(transport, gate, ledger, places)
        self.people = dict(people or {})   # pubkey -> Principal, from the workspace's own records

    def new_label(self, op, args):
        if op.name != "create_group":
            return "open"
        text = args.get("label", "open")
        perm.label(text)                   # one known label, never a list
        return text

    def admit(self, p, op, desktop, args, place):
        if op.name == "create_group" and args.get("channel") in self.places:
            raise perm.Refused("that group exists; its label cannot be set again")
        if op.name == "create_group" and perm.rank(self.new_label(op, args)) >= perm.CLASSES.index("confidential") \
                and args.get("visibility", "private") != "private":
            raise perm.Refused("a classified group is private")
        if op.name == "add_member" and args["member_kind"] != "service" \
                and perm.rank(place.label) >= perm.CLASSES.index("confidential"):
            joiner = self.people.get(args["pubkey"])
            if joiner is None or joiner.kind != args["member_kind"] or not perm.cleared(joiner, place.label):
                raise perm.Refused("the person or agent joining is not cleared for that group")

    def record(self, p, op, desktop, args, checks):
        if op.name == "create_group" and args.get("channel"):
            self.places[args["channel"]] = perm.Place(
                desktop, checks["target_class"], args.get("visibility", "private") == "private", frozenset({p.id}))
        if op.name == "add_member" and args["pubkey"] in self.people:
            old = self.places[args["channel"]]
            self.places[args["channel"]] = perm.Place(
                old.desktop, old.label, old.private, old.members | {self.people[args["pubkey"]].id})

    def validate(self, op, args):
        # Buzz's own 'group' channel type refuses agents (E0010), so AURORA Groups are stream or forum.
        if op.name == "create_group" and args["type"] not in ("stream", "forum"):
            raise perm.Refused("an AURORA group is a Buzz stream or forum")
        if op.name == "create_group" and args.get("visibility", "private") not in ("open", "private"):
            raise perm.Refused("a group is open or private")
        if op.name == "open_dm" and not 1 <= len(set(args["others"])) <= 8:
            raise perm.Refused("a direct message holds at most 9 including the sender")
        if op.name == "add_member" and args["member_kind"] not in ("person", "agent", "service"):
            raise perm.Refused("member is a person, an agent, or the AURORA service")

    def build(self, op, args):
        if op.name == "read_group":
            return {"query": [{"#h": [args["channel"]]}]}
        tags, content = [], args.get("text", "")
        if "channel" in args:
            tags.append(["h", args["channel"]])
        if op.name == "react":
            tags.append(["e", args["event"]]); content = args["emoji"]
        if op.name == "create_group":
            tags += [["name", args["name"]], ["channel_type", args["type"]], ["visibility", args.get("visibility", "private")]]
        if op.name == "add_member":
            tags += [["p", args["pubkey"]], ["role", {"agent": "bot", "service": "admin"}.get(args["member_kind"], "member")]]
        if op.name == "open_dm":
            tags += [["p", k] for k in sorted(set(args["others"]))]
        event = {"kind": self.KINDS[op.name], "tags": tags, "content": content}
        if op.name == "add_member" and args["member_kind"] == "agent":
            event["signer"] = SERVICE        # a person's signature is refused for an owner_only agent
        return event
