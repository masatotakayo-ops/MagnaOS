"""Buzz: unsigned Nostr events; the caller signs with the person's or agent's key."""
from .. import permissions as perm
from .base import Adapter, Op

class Buzz(Adapter):
    component = "buzz"
    place_param = "channel"
    ops = (
        Op("read_group", "read", "buzz.query", "Show what was said in that group", ("channel",)),
        Op("post", "send", "buzz.stream_message", "Send this to the group", ("channel", "text")),
        Op("react", "send", "buzz.reaction", "React to that message", ("channel", "event", "emoji")),
        Op("create_group", "write", "buzz.create_group", "Start a group", ("name", "type")),
        Op("add_member", "access", "buzz.put_user", "Add them to the group", ("channel", "pubkey", "member_kind")),
        Op("open_dm", "write", "buzz.dm_open", "Message these people", ("others",)),
        Op("canvas", "write", "buzz.canvas", "Update the canvas", ("channel", "text")),
    )
    KINDS = {"post": 9, "react": 7, "create_group": 9007, "add_member": 9000, "open_dm": 41010, "canvas": 40100}

    def __init__(self, transport, gate, ledger, places=None, people=None):
        super().__init__(transport, gate, ledger, places)
        self.people = dict(people or {})   # pubkey -> Principal, from the workspace directory

    def admit(self, args):
        """A confidential, restricted, or area group takes only a joiner the directory shows as cleared."""
        joiner = self.people.get(args["pubkey"])
        kind = {"service": "agent"}.get(args["member_kind"], args["member_kind"])
        if joiner is not None and joiner.kind != kind:
            raise perm.Refused("the directory says this member is a %s" % joiner.kind)
        place = self.places.get(args["channel"])
        if place is None:                  # the base adapter refuses an unknown place
            return
        area, level = perm.label(place.label)
        if not area and level < perm.CLASSES.index("confidential"):
            return
        if joiner is None:
            raise perm.Refused("unknown member: not in the directory")
        perm.signed_in(joiner)
        if not perm.cleared(joiner, place.label):
            raise perm.Refused("the joiner is not cleared for that group")

    def validate(self, op, args):
        # Buzz's own 'group' channel type refuses agents (E0010), so AURORA Groups are stream or forum.
        if op.name == "create_group" and args["type"] not in ("stream", "forum"):
            raise perm.Refused("an AURORA group is a Buzz stream or forum")
        if op.name == "open_dm" and not 1 <= len(set(args["others"])) <= 8:
            raise perm.Refused("a direct message holds at most 9 including the sender")
        if op.name == "add_member" and args["member_kind"] not in ("person", "agent"):
            raise perm.Refused("member is a person or an agent")
        if op.name == "add_member":
            self.admit(args)

    def build(self, op, args):
        if op.name == "read_group":
            return {"query": [{"#h": [args["channel"]]}]}
        tags, content = [], args.get("text", "")
        if "channel" in args:
            tags.append(["h", args["channel"]])
        if op.name == "react":
            tags.append(["e", args["event"]]); content = args["emoji"]
        if op.name == "create_group":
            tags += [["name", args["name"]], ["channel_type", args["type"]]]
        if op.name == "add_member":
            tags += [["p", args["pubkey"]], ["role", "bot" if args["member_kind"] == "agent" else "member"]]
        if op.name == "open_dm":
            tags += [["p", k] for k in sorted(set(args["others"]))]
        return {"kind": self.KINDS[op.name], "tags": tags, "content": content}
