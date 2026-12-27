"""First-run setup: on an empty realm, one person with the setup code creates the workspace, the first
Owner and the other people in Keycloak, the desktops (realm groups), and the model setting. After that
it is closed. The record lives in the workspace Ledger, so it survives a restart.

kc is the Keycloak port: has_users(), add_group(name), add_user(person) -> id, delete_user(id).
models() is what the model service offers right now."""
import dataclasses, hmac, json, re, threading
from aurora_contracts import permissions as perm
from . import desktops
from .ledger import replay
from .restore import table

ROLES = ("Admin", "Member", "Viewer")          # one Owner: the person who sets up. A Guest needs an end date.
# names AURORA itself signs and records under: a person with one would share that key and that history
TAKEN = ("aurora", "aurora-ask", "aurora-service", "checker", "yield-analyst")
USER = re.compile(r"[a-z0-9][a-z0-9._-]{1,39}")
MAIL = re.compile(r"[^@\s]{1,60}@[^@\s]{1,60}\.[^@\s]{2,24}")
MIN_PASSWORD = 12

def no(why):
    return perm.Refused("setup refused: " + why)

def _text(v, what, longest=40):
    v = " ".join(v.split()) if isinstance(v, str) else ""
    if not v or len(v) > longest or any(c in v for c in "<>\\") or not v.isprintable():
        raise no("%s needs 1 to %d characters, without < > or backslash" % (what, longest))
    return v

def desktop_key(name):
    """'Line 4' -> 'line_4'. None for Personal: everyone has that one already."""
    key = "_".join(_text(name, "a desktop name", 24).lower().split())
    if key == desktops.MINE:
        return None
    if not desktops.GROUP.fullmatch(key) or desktops.reserved(key):
        raise no("desktop name %r: use letters a to z, digits, and spaces, not starting with p_" % name)
    return key

def check(a, offered):
    """The whole request is checked before anything is created."""
    if not isinstance(a, dict):
        raise no("the request is not a setup")
    name = _text(a.get("workspace"), "the workspace name")
    named = {}
    for n in a.get("desktops") or []:
        key = desktop_key(n)
        if key is None:
            continue
        if key in named:
            raise no("two desktops are both called %s" % key)
        named[key] = _text(n, "a desktop name", 24)
    if len(named) < 2:
        raise no("a workspace needs at least two shared desktops besides Personal")
    model = a.get("model")
    if model not in offered:
        raise no("the model must be one the model service offers: %s" % ", ".join(offered))
    people, users, mails = [], set(), set()
    rows = [dict(a.get("owner") or {}, role="Owner", desktops=list(named.values()))] + list(a.get("people") or [])
    for i, r in enumerate(rows):
        user = str(r.get("username", "")).strip().lower()
        mail = str(r.get("email", "")).strip().lower()
        if len(user) < 3 or not USER.fullmatch(user) or user.startswith("service-account"):
            raise no("user name %r: 3 to 40 of a to z, digits, dot, dash, underscore" % user)
        if user in TAKEN:
            raise no("user name %r is used by AURORA itself" % user)
        if not MAIL.fullmatch(mail):
            raise no("%s needs an email address" % user)
        if user in users or mail in mails:
            raise no("%s is listed twice" % user)
        users.add(user), mails.add(mail)
        password = r.get("password")
        if not isinstance(password, str) or len(password) < MIN_PASSWORD:
            raise no("the password for %s needs at least %d characters" % (user, MIN_PASSWORD))
        role = r.get("role", "Member")
        if i and role not in ROLES:
            raise no("%s can be Admin, Member, or Viewer: there is one Owner" % user)
        groups = [k for k in (desktop_key(n) for n in r.get("desktops") or []) if k]
        unknown = [k for k in groups if k not in named]
        if unknown:
            raise no("%s is put on a desktop that does not exist: %s" % (user, unknown[0]))
        people.append({"username": user, "email": mail, "password": password, "role": role,
                       "name": _text(r.get("name"), "the name of " + user), "desktops": sorted(set(groups))})
    return {"workspace": name, "desktops": named, "model": model, "airgap": a.get("airgap") is True,
            "people": people}

class FirstRun:
    def __init__(self, top, kc, code, models):
        self.top, self.kc, self.code, self.models = top, kc, code or "", models
        state = json.loads(json.dumps(replay(top.ledger.events)))
        self.record = dict(table(state, "setup.record"))
        top.ledger.watched["setup"] = lambda: {"setup.record[%s]" % k: v for k, v in self.record.items()}
        self.lock = threading.Lock()

    @property
    def done(self):
        return bool(self.record.get("done"))

    def roster(self):
        """The people the wizard made: user name -> role and desktops."""
        return self.record.get("roster") or {}

    def person(self, p):
        """A signed-in person under the name they chose. Keycloak makes its own subject for a new user, so
        without this the screens, the Buzz keys, and the Ledger know them as a number. Only the subject
        recorded at setup is renamed: a later account with the same user name keeps its own subject."""
        for name, r in self.roster().items():
            if p.kind == "person" and r["sub"] == p.id:
                return dataclasses.replace(p, id=name)
        return p

    def closed(self):
        """Why setup cannot run, or None."""
        if self.done:
            return "this workspace is already set up"
        if not self.code:
            return "no setup code is configured on this server"
        if not self.record.get("started") and self.kc.has_users():
            return "the realm already has people, so this server is not empty"

    def run(self, a):
        with self.lock:
            given = a.get("code") if isinstance(a, dict) else None
            if not self.code or not isinstance(given, str) or not hmac.compare_digest(given.encode(), self.code.encode()):
                raise no("the setup code is wrong")
            why = self.closed()
            if why:
                raise no(why)
            plan = check(a, self.models())
            self._note(started=True)
            made = []
            try:
                for key in plan["desktops"]:
                    self.kc.add_group(key)
                for person in plan["people"]:
                    made.append(self.kc.add_user(person))
            except Exception:
                for uid in made:                # half a workspace is worse than none
                    self.kc.delete_user(uid)
                raise
            owner = perm.Principal(made[0], "Owner")
            if plan["airgap"]:
                self.top.settings.set("sys.airgap", owner, True, src="settings")
            self.top.settings.set("sys.model", owner, plan["model"], src="settings")
            self._note(done=True, workspace=plan["workspace"], model=plan["model"], owner=made[0],
                       desktops=plan["desktops"], people=len(made),
                       roster={x["username"]: {"sub": uid, "role": x["role"], "desktops": x["desktops"]}
                               for x, uid in zip(plan["people"], made)})
            with self.top.ledger.lock:
                self.top.ledger.emit("admin.action", owner.id, "workspace",
                                     data={"cat": "setup", "act": "finished", "obj": plan["workspace"]})
            return {"workspace": plan["workspace"], "desktops": sorted(plan["desktops"]), "people": len(made)}

    def _note(self, **values):
        with self.top.ledger.lock:
            self.record.update(values)
            self.top.ledger.commit("aurora", "setup")

# ---- the served pages
SPACES = re.compile(rb"const SPACES=\[\{n:'Plant'.*?\}\];")
LOOKS = (("#34E3C2", "#1E7BE8", "plant"), ("#7C6CF2", "#3AA0FF", "finance"), ("#62B4FF", "#34E3C2", "space"),
         ("#B57CF2", "#F25F8C", "space"))

def _js(v):
    return json.dumps(v).replace("<", "\\u003c").encode()

def _before_end(html, extra):
    head, mark, tail = html.rpartition(b"</body>")
    return head + extra + mark + tail if mark else html + extra

def home(html, run, mine):
    """The signed-in page of a set-up workspace: its name, and only the desktops this person is on."""
    if not run.done:
        return html
    named = run.record["desktops"]
    spaces = []
    for i, key in enumerate(mine):
        g1, g2, glyph = LOOKS[i % len(LOOKS)]
        if key == desktops.MINE:
            spaces.append({"n": "Personal", "d": "Your own notes and tasks", "g": ["#FFB36B", "#F25F8C"], "gl": "personal", "st": [0, 0]})
        else:
            label = named.get(key, key.replace("_", " ").capitalize())
            spaces.append({"n": label, "d": "Shared desktop", "g": [g1, g2], "gl": glyph, "st": [0, 0]})
    html, n = SPACES.subn(lambda _m: b"const SPACES=" + _js(spaces) + b";", html)
    if n != 1:
        raise RuntimeError("the mockup's desktop list to replace was not found")
    name = (b"<script>(function t(){if(window.COMPANY)COMPANY.set(" + _js(run.record["workspace"]) +
            b",'setup');else setTimeout(t,100)})()</script>"
            # the mockup's "New desktop" card adds one in this page only, so it is not offered
            b"<style>.wk-new{display:none!important}</style>")
    return _before_end(html, name)

def wizard(html, script):
    """The mockup's own wizard, with the script that sends its answers to POST /setup."""
    return _before_end(html, b"<script>" + script + b"</script>")
