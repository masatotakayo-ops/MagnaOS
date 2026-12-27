"""Skyfall Mac agent through its 9 MCP tools (source only, not run here: needs macOS)."""
from .. import permissions as perm
from .base import Adapter, Op

_READ = ("look", "screenshot")

class Skyfall(Adapter):
    component = "skyfall"
    ops = tuple(
        Op(n, "read" if n in _READ else "write" if n == "stop" else "outside_write",
           "skyfall." + n, "On my Mac: " + n, req, opt)
        for n, req, opt in (("look", (), ("app", "find")), ("screenshot", (), ("app",)), ("click", ("id",), ()),
                            ("type", ("id", "text"), ("submit",)), ("press", ("keys",), ()),
                            ("scroll", ("direction",), ("id", "amount")), ("drag", ("id", "lines"), ()),
                            ("open", (), ("app", "url")), ("stop", (), ())))

    def validate(self, op, args):
        if op.name == "open" and len(args) != 1:
            raise perm.Refused("open takes an app or a web address, not both")

    def build(self, op, args):
        return {"mcp_tool": op.name, "arguments": args}
