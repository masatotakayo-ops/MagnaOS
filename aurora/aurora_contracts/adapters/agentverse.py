"""AgentVerse cloudd. Its APIs have no authorization of their own, so only this gate admits calls."""
import os, re
from urllib.parse import quote
from .. import permissions as perm
from .base import Adapter, Op

NAME = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")

def hidden(parts):
    # agentd resolves a relative path against the engine's HOME (agentd/src/fs.rs:29), so ".claude/settings.json" is the
    # same file as "~/.claude/settings.json". Engine permissions, hooks, keys, and shell start files are all dot
    # names. Refusing every dot name also refuses .gitignore: deny by default.
    return any(p.startswith(".") and p not in (".", "..") for p in parts)

def safe_path(root, rel):
    """Stay inside the project, following symlinks, including dangling ones (E0014)."""
    # agentd trims the path and expands "~" (agentd/src/fs.rs:27-33), so check what agentd will see.
    if (not isinstance(rel, str) or not rel or rel != rel.strip() or rel.startswith(("/", "~"))
            or "\0" in rel or ".." in rel.split("/") or hidden(rel.split("/"))):
        raise perm.Refused("path must be relative and inside the project")
    base = os.path.realpath(root)
    full = os.path.realpath(os.path.join(base, rel))
    if full != base and not full.startswith(base + os.sep):
        raise perm.Refused("path leaves the project through a link")
    if hidden(os.path.relpath(full, base).split(os.sep)):
        raise perm.Refused("path reaches a hidden file through a link")
    return full

class AgentVerse(Adapter):
    component = "agentverse"
    ops = (
        Op("list_projects", "read", "agentverse.projects", "Show my projects"),
        Op("delete_project", "delete", "agentverse.project", "Delete project X", ("name",)),
        Op("grant", "access", "agentverse.grants", "Give project X storage", ("name", "capability"), ("app",)),
        Op("read_file", "read", "agentverse.fs_file", "Open this file", ("name", "path")),
        Op("write_file", "write", "agentverse.fs_file", "Save this file", ("name", "path", "content")),
        Op("prompt", "write", "agentverse.prompt", "Ask the engine in project X", ("name", "session", "content")),
        Op("answer_permission", "access", "agentverse.permission", "Allow that tool", ("name", "session", "request_id", "behavior"), ("message",)),
    )
    HTTP = {"list_projects": ("GET", "/api/projects"), "delete_project": ("DELETE", "/api/projects/{name}"),
            "grant": ("POST", "/api/projects/{name}/grants"),
            "read_file": ("GET", "/api/projects/{name}/fs/file"), "write_file": ("PUT", "/api/projects/{name}/fs/file"),
            "prompt": ("POST", "/api/projects/{name}/sessions/{session}/prompt"),
            "answer_permission": ("POST", "/api/projects/{name}/sessions/{session}/permission")}

    def __init__(self, transport, gate, ledger, project_root):
        super().__init__(transport, gate, ledger)
        self.project_root = project_root   # name -> AURORA's view of that project's agentd HOME, nothing narrower

    def validate(self, op, args):
        for k in ("name", "session"):
            if k in args and not NAME.fullmatch(str(args[k])):
                raise perm.Refused("bad %s" % k)
        # remember, scope, and permissions are never accepted: a standing permission would skip the gate.
        if op.name == "answer_permission" and args["behavior"] not in ("allow", "deny"):
            raise perm.Refused("behavior is allow or deny")
        if "path" in args:
            safe_path(self.project_root(args["name"]), args["path"])

    def build(self, op, args):
        method, path = self.HTTP[op.name]
        path = path.format(**{k: quote(str(v), safe="") for k, v in args.items()})
        if "path" in args:
            path += "?path=" + quote(args["path"])
        if op.name == "write_file":   # cloudd api.rs:765 passes the raw body; agentd writes it verbatim
            if not isinstance(args["content"], (str, bytes)):
                raise perm.Refused("file content is text or bytes")
            raw = args["content"]
            return {"method": method, "path": path, "body": raw.encode() if isinstance(raw, str) else raw}
        body = {k: v for k, v in args.items() if k not in ("name", "session", "path")}
        return {"method": method, "path": path, "body": body or None}
