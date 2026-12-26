"""OpenShell (sandbox gateway, gRPC). Secrets are never read back through AURORA."""
from .base import BaseAdapter, read, act, refuse

P = "proto/openshell.proto"
def rpc(n): return (P, "rpc %s(" % n)

class Adapter(BaseAdapter):
    name, version = "openshell", "f43e070"
    OPS = {
        "health": read("Health", rpc("Health")), "get": read("GetSandbox", rpc("GetSandbox")),
        "list": read("ListSandboxes", rpc("ListSandboxes")),
        "create": act("CreateSandbox", ["run"], rpc("CreateSandbox")),
        "exec": act("ExecSandbox", ["run"], rpc("ExecSandbox")),
        "stop": act("StopSandbox", ["write"], rpc("StopSandbox")),
        "delete": act("DeleteSandbox", ["delete"], rpc("DeleteSandbox")),
        "secret.reveal": refuse("RevealSecret", rpc("RevealSecret")),
        "provider.credentials": refuse("GetProviderCredentials", (P, "rpc GetProviderCredentials")),
    }
