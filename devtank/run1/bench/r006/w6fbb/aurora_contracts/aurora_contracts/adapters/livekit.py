"""LiveKit (meetings) and LiveKit Agents (voice). Recording needs consent from everyone."""
from .base import BaseAdapter, read, act
from ..permissions import Denied

S = "pkg/service/roomservice.go"
def rs(n): return (S, "func (s *RoomService) %s(" % n)

class Adapter(BaseAdapter):
    name, version = "livekit", "dc8dcc1"
    OPS = {
        "rooms.list": read("ListRooms", rs("ListRooms")),
        "participants.list": read("ListParticipants", rs("ListParticipants")),
        "room.create": act("CreateRoom", ["write"], rs("CreateRoom")),
        "room.delete": act("DeleteRoom", ["delete"], rs("DeleteRoom")),
        "participant.remove": act("RemoveParticipant", ["access"], rs("RemoveParticipant")),
        "data.send": act("SendData", ["send"], rs("SendData")),
        "agent.dispatch": act("AgentDispatch.CreateDispatch", ["access"], ("pkg/service/server.go", "NewAgentDispatchServiceServer")),
        "record.start": act("Egress.StartRoomCompositeEgress", ["write"]),
    }

    def validate(self, op, args, desktop):
        if op == "record.start":
            present, agreed = set(args.get("present", ())), set(args.get("consented", ()))
            if not present or present - agreed:
                raise Denied("recording needs consent from everyone present")
