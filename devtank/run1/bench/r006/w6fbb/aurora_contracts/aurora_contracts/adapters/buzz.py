"""Buzz (people and groups; signed events). AURORA Groups are stream or forum channels, never
type 'group' (people only). A direct message holds at most 9 people including the caller."""
from .base import BaseAdapter, read, act
from ..permissions import Denied

K, G, RT = "crates/buzz-core/src/kind.rs", "crates/buzz-relay/src/handlers/groups.rs", "crates/buzz-relay/src/router.rs"
DM_CAP = 9
def kind(name, n): return (K, "pub const %s: u32 = %d;" % (name, n))

class Adapter(BaseAdapter):
    name, version = "buzz", "82f5941"
    OPS = {
        "query": read("POST /query", (RT, '.route("/query"')),
        "message.post": act("event 9", ["send"], kind("KIND_STREAM_MESSAGE", 9)),
        "forum.post": act("event 45001", ["send"], kind("KIND_FORUM_POST", 45001)),
        "canvas.write": act("event 40100", ["write"], kind("KIND_CANVAS", 40100)),
        "dm.open": act("event 41010", ["send"], kind("KIND_DM_OPEN", 41010)),
        "channel.create": act("event 9007", ["access"], kind("KIND_NIP29_CREATE_GROUP", 9007)),
        "member.add": act("event 9000", ["access"], kind("KIND_NIP29_PUT_USER", 9000)),
        "member.remove": act("event 9001", ["access"], kind("KIND_NIP29_REMOVE_USER", 9001)),
    }

    def validate(self, op, args, desktop):
        if op == "channel.create":
            if args.get("type") not in ("stream", "forum"):
                raise Denied("AURORA groups are stream or forum")
            if args.get("classification") in ("confidential", "restricted") and args.get("visibility") != "private":
                raise Denied("a classified channel is private")
        if op == "dm.open" and len(set(args.get("others", ()))) + 1 > DM_CAP:
            raise Denied("a direct message holds at most 9 including you")
