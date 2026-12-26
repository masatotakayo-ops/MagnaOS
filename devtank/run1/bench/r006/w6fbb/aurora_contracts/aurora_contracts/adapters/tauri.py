"""Tauri (app shell). The shell holds no business logic: its commands are a closed list, and none
of them has a workspace effect. Everything else goes to the server."""
from .base import BaseAdapter, read, act, refuse
from ..permissions import Denied

A = "crates/tauri/src/ipc/authority.rs"
SHELL_PERMISSIONS = frozenset({"core:default", "core:window:allow-minimize", "core:window:allow-close"})

class Adapter(BaseAdapter):
    name, version = "tauri", "3da5856"
    OPS = {"capability.add": act("add_capability", ["access"], (A, "pub fn add_capability(")),
           "shell.exec": refuse("plugin:shell|execute"), "fs.write": refuse("plugin:fs|write_file")}

    def validate(self, op, args, desktop):
        if op == "capability.add" and not set(args.get("permissions", ["?"])) <= SHELL_PERMISSIONS:
            raise Denied("permission outside the shell list")
