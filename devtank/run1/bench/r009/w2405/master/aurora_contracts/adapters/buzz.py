"""Buzz: unsigned Nostr events; the caller signs with the person's or agent's key."""
from .. import permissions as perm
from .base import Adapter, Op

class Buzz(Adapter):
    component = "buzz"
    ops = (
        Op("post", "send", "buzz.stream_message", "Send this to the group", ("channel", "text")),
        Op("react", "send", "buzz.reaction", "React to that message", ("channel", "event", "emoji")),
        Op("create_group", "write", "buzz.create_group", "Start a group", ("name", "type")),
        Op("add_member", "access", "buzz.put_user", "Add them to the group", ("channel", "pubkey", "member_kind")),
        Op("open_dm", "write", "buzz.dm_open", "Message these people", ("others",)),
        Op("canvas", "write", "buzz.canvas", "Update the canvas", ("channel", "text")),
    )
    KINDS = {"post": 9, "react": 7, "create_group": 9007, "add_member": 9000, "open_dm": 41010, "canvas": 40100}

    def __init__(self, transport, gate, ledger, groups=None):
        """groups(channel id) -> perm.Group, AURORA's own record. With none, no group is known."""
        super().__init__(transport, gate, ledger)
        self.groups = groups or (lambda channel: None)

    def place(self, p, op, args, desktop, sources):
        if "channel" not in args:
            return
        if not isinstance(args["channel"], str):
            raise perm.Refused("channel is an id")
        # adding a member carries no content, so there is nothing to name
        perm.check_group(p, op.effect, self.groups(args["channel"]), desktop,
                         [] if op.name == "add_member" else sources)

    def validate(self, op, args):
        # Buzz's own 'group' channel type refuses agents (E0010), so AURORA Groups are stream or forum.
        if op.name == "create_group" and args["type"] not in ("stream", "forum"):
            raise perm.Refused("an AURORA group is a Buzz stream or forum")
        if op.name == "open_dm" and not 1 <= len(set(args["others"])) <= 8:
            raise perm.Refused("a direct message holds at most 9 including the sender")
        if op.name == "add_member" and args["member_kind"] not in ("person", "agent"):
            raise perm.Refused("member is a person or an agent")

    def build(self, op, args):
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
