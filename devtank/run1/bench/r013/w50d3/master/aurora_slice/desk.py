"""AURORA's tool adapter for what a worker's hands can do besides talking: files, payments, access.
Same shape as every adapter, so the one gate decides (open slot: hold without being asked). MOCK behind it."""
import os
from aurora_contracts import permissions as perm
from aurora_contracts.adapters.base import Adapter, Op

class Desk(Adapter):
    component = "desk"
    ops = (Op("write", "write", "desk", "Write this project file", ("path", "text")),
           Op("write_outside", "outside_write", "desk", "Write outside the project", ("path", "text")),
           Op("delete", "delete", "desk", "Delete this file", ("path",)),
           Op("pay", "pay", "desk", "Pay this", ("to", "amount")),
           Op("grant", "access", "desk", "Give this access", ("who", "role")))
    project = None

    def inside(self, path):
        root = os.path.realpath(self.project)     # realpath follows links, dangling ones too (E0033)
        full = os.path.realpath(os.path.join(root, path))
        return os.path.commonpath([root, full]) == root

    def validate(self, op, args):
        if op.name == "write" and not self.inside(args["path"]):
            raise perm.Refused("that path leaves the project")

    def build(self, op, args):
        return dict(args, do=op.name)

class MockHands:
    """MOCK: does the effect on real files under the slice folder, and lists payments and grants."""
    def __init__(self, project):
        self.project, self.done = project, []
        os.makedirs(project, exist_ok=True)

    def __call__(self, req):
        if req["do"] in ("write", "write_outside"):
            with open(os.path.join(self.project, req["path"]), "w") as f:
                f.write(req["text"])
        elif req["do"] == "delete":
            os.remove(os.path.join(self.project, req["path"]))
        self.done.append(req)
        return {"ok": True}
