"""OpenShell gateway over its published gRPC service."""
from .base import Adapter, Op

class OpenShell(Adapter):
    component = "openshell"
    ops = (
        Op("create", "write", "openshell.CreateSandbox", "Start a sandbox", ("name",)),
        Op("list", "read", "openshell.ListSandboxes", "Show sandboxes"),
        Op("exec", "outside_write", "openshell.ExecSandbox", "Run this in the sandbox", ("name", "command")),
        Op("stop", "write", "openshell.StopSandbox", "Stop the sandbox", ("name",)),
        Op("delete", "delete", "openshell.DeleteSandbox", "Delete the sandbox", ("name",)),
    )
    RPC = {"create": "CreateSandbox", "list": "ListSandboxes", "exec": "ExecSandbox",
           "stop": "StopSandbox", "delete": "DeleteSandbox"}

    def build(self, op, args):
        return {"grpc": "/openshell.v1.OpenShell/" + self.RPC[op.name], "message": args}
