"""Ask as a source of setting changes: plain words become a closed list of (key, value), which the
settings contract admits or refuses like any other change. In production a model may produce the
list; this grammar is the floor that runs without one. Not understood means nothing changes."""
import re
from . import permissions as perm
from .settings import CATALOG

_TIME = re.compile(r"^(\d{1,2})(?::(\d\d))? ?(am|pm)?$")
_QUIET = re.compile(r"^(?:turn|switch) (?:(on|off) quiet hours|quiet hours (on|off))"
                    r"(?: (?:at|from) (.+?))?(?: (?:to|until) (.+))?$")
_FLAG = re.compile(r"^(?:turn|switch) (on|off) (.+)$")

def minutes(text):
    """"10 pm", "10:30pm", or "22:00". A bare "10" is ambiguous and refused."""
    m = _TIME.match(text)
    if not m or not (m[2] or m[3]):
        raise perm.Refused("say the time as 10 pm or 22:00")
    h, mins, half = int(m[1]), int(m[2] or 0), m[3]
    if mins > 59 or h > (12 if half else 23) or (half and h < 1):
        raise perm.Refused("not a time of day: %s" % text)
    if half:
        h = h % 12 + (12 if half == "pm" else 0)
    return h * 60 + mins

def intent(text):
    t = " ".join(text.lower().split()).rstrip(".!")
    t = t.removeprefix("please ").removesuffix(" please")
    m = _QUIET.match(t)
    if m:
        on = (m[1] or m[2]) == "on"
        if not on and (m[3] or m[4]):
            raise perm.Refused("say either off, or on with times")
        times = [(k, minutes(v)) for k, v in (("me.quietFrom", m[3]), ("me.quietTo", m[4])) if v]
        return times + [("me.quiet", on)]
    m = _FLAG.match(t)
    keys = [k for k, s in CATALOG.items() if m and s["type"] == "bool" and s["label"].lower() == m[2]]
    if len(keys) == 1:
        return [(keys[0], m[1] == "on")]
    raise perm.Refused("I did not understand which setting to change")

class Ask:
    def __init__(self, settings):
        self.settings, self.done = settings, {}      # person id -> stack of history numbers

    def request(self, text, p, desktop=None):
        """Apply a request for the signed-in person who typed it; all of it or none."""
        changes = intent(text)
        for key, value in changes:
            self.settings.admit(key, p, value, desktop, "ask")
        made = []
        try:
            for key, value in changes:
                made.append(self.settings.set(key, p, value, desktop, src="ask"))
        except Exception:
            for n in reversed(made):
                self.settings.undo(n, p, src="ask")
            raise
        self.done.setdefault(p.id, []).append(made)
        return made

    def undo(self, p):
        """Take back this person's last request; refused whole if any part changed since."""
        if p is None or not p.authenticated or not self.done.get(p.id):
            raise perm.Refused("nothing to undo")
        made = self.done[p.id][-1]
        for n in made:
            self.settings.undoable(n, p, "ask")
        for n in reversed(made):
            self.settings.undo(n, p, src="ask")
        self.done[p.id].pop()
