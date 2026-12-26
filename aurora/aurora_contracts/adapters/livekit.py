"""LiveKit server RoomService over Twirp. Agents are always visible participants."""
from .. import permissions as perm
from .base import Adapter, Op

class LiveKit(Adapter):
    component = "livekit"
    place_param = "room"
    ops = (
        Op("start_meeting", "write", "livekit.CreateRoom", "Start a meeting now", ("name",)),
        Op("who_is_there", "read", "livekit.ListParticipants", "Who is in the meeting", ("room",)),
        Op("remove", "access", "livekit.RemoveParticipant", "Remove them from the meeting", ("room", "identity")),
        Op("send_note", "send", "livekit.SendData", "Send this to the meeting", ("room", "data")),
        Op("set_permission", "access", "livekit.UpdateParticipant", "Let them speak", ("room", "identity", "permission")),
        Op("end_meeting", "delete", "livekit.DeleteRoom", "End the meeting", ("room",)),
    )
    RPC = {"start_meeting": "CreateRoom", "who_is_there": "ListParticipants", "remove": "RemoveParticipant",
           "send_note": "SendData", "set_permission": "UpdateParticipant", "end_meeting": "DeleteRoom"}

    def validate(self, op, args):
        if op.name == "set_permission" and args["permission"].get("hidden"):
            raise perm.Refused("no hidden participants: everyone sees who is listening")

    def build(self, op, args):
        return {"method": "POST", "path": "/twirp/livekit.RoomService/" + self.RPC[op.name], "body": args}
