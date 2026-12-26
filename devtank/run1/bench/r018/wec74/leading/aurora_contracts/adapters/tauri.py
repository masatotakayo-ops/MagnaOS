"""Tauri app shell: the webview gets only these commands. No shell or file system permission."""
from .base import Adapter, Op

class Tauri(Adapter):
    component = "tauri"
    ops = (
        Op("title", "write", "tauri.set_title", "Rename this window", ("label", "value")),
        Op("show", "write", "tauri.show", "Show the window", ("label",)),
        Op("hide", "write", "tauri.hide", "Hide the window", ("label",)),
        Op("focus", "write", "tauri.set_focus", "Bring the window forward", ("label",)),
        Op("emit", "write", "tauri.emit", "Tell the app something happened", ("event", "payload")),
    )
    PERMISSION = {"title": "core:window:allow-set-title", "show": "core:window:allow-show",
                  "hide": "core:window:allow-hide", "focus": "core:window:allow-set-focus",
                  "emit": "core:event:allow-emit"}

    def capability(self):
        """The capability file the shell ships with."""
        return {"identifier": "aurora-shell", "windows": ["main"],
                "permissions": sorted(self.PERMISSION.values())}

    def build(self, op, args):
        return {"permission": self.PERMISSION[op.name], "args": args}
