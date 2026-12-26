import os
from .. import need


def forward(send, principal, method, path):
    """Deny by default: AgentVerse's own APIs have no authorization."""
    need(principal and principal.get("role"), "unauthenticated call refused")
    return send(method, path)


def safe_path(root, rel):
    """Refuse any path that leaves the project, dangling symlinks included."""
    root = os.path.realpath(root)
    full = os.path.realpath(os.path.join(root, rel))
    need(os.path.commonpath([root, full]) == root, "path leaves the project")
    return full
