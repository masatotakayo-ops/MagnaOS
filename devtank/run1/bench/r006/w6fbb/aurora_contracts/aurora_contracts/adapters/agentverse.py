"""AgentVerse (base). Its APIs have no authorization, so this front gate is the only one.
File writes must stay inside the project even through a dangling symlink."""
import os
from .base import BaseAdapter, read, act, refuse
from ..permissions import Denied

API, AG = "cloudd/src/api.rs", "agents/src/main.rs"

def safe_path(root, rel):
    """Resolve every link, including dangling ones, and require the result inside root."""
    if not rel or os.path.isabs(rel) or ".." in rel.split("/") or "\0" in rel:
        raise Denied("bad path")
    real_root = os.path.realpath(root)
    real = os.path.realpath(os.path.join(real_root, rel))
    if os.path.commonpath([real_root, real]) != real_root or real == real_root:
        raise Denied("path leaves the project")
    return real

class Adapter(BaseAdapter):
    name, version = "agentverse", "9cf7afa"
    OPS = {
        "projects.list": read("GET /api/projects", (API, '.route("/projects", get(list_projects)')),
        "projects.apply": act("POST /api/projects", ["write"], (API, ".post(apply_project)")),
        "projects.delete": act("DELETE /api/projects/{name}", ["delete"], (API, "delete(delete_project)")),
        "grants.add": act("POST /api/projects/{name}/grants", ["access"], (API, '"/projects/{name}/grants", post(grant)')),
        "sessions.prompt": act("POST /api/projects/{name}/sessions/{id}/prompt", ["run"], (API, "post(session_prompt)")),
        "sessions.permission": act("POST /api/projects/{name}/sessions/{id}/permission", ["access"], (API, "post(session_permission)")),
        "terminal.create": act("POST /api/projects/{name}/ptys", ["run"], (API, ".post(pty_create)")),
        "mcp.set": act("POST /api/projects/{name}/mcp", ["access"], (API, ".post(project_mcp_set)")),
        "files.write": act("PUT file", ["write"], (API, "/projects/{name}/fs/find")),
        "routines.list": read("GET /agents/api/routines", (AG, '"/agents/api/routines", get(')),
        "routines.create": act("POST /agents/api/routines", ["write"], (AG, "post(routines::routines_create)")),
        "internal.any": refuse("/api/internal/*"),
    }

    def __init__(self, gate, transport, projects=None):
        """projects: name -> (desktop it belongs to, root folder)."""
        super().__init__(gate, transport)
        self.projects = projects or {}

    def validate(self, op, args, desktop):
        for k in ("name", "id"):
            v = str(args.get(k, "x"))
            if not v or v in (".", "..") or any(c in v for c in "/\\%?#"):
                raise Denied("bad path segment in " + k)
        if "{name}" in self.OPS[op].wire or op == "files.write":
            home, root = self.projects.get(args.get("name"), (None, None))
            if home != desktop:
                raise Denied("project is not on this desktop")
            if op == "files.write":
                return dict(args, path=safe_path(root, args.get("path", "")))
