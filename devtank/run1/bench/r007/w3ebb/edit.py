"""Apply the merge edits to the copy of the E0033 master. Run from bench/r007/w3ebb."""
import json, pathlib, re, collections
M = pathlib.Path("master")
def sub(path, old, new, n=1):
    p = M / path; t = p.read_text()
    assert t.count(old) >= 1, (path, old)
    p.write_text(t.replace(old, new, n))

# ---- 1. typed event payloads (trunk open slot 1) -------------------------------------------------
# "type" required; "type?" optional; "|null" nullable. Keys follow the mockup's own emit calls.
F = {
 "admin.action": "cat:str act:str obj:str src:str?", "airgap.off": "src:str", "airgap.on": "src:str",
 "artifact.created": "id:str name:str type:str", "budget.warn": "id:str used:num cap:num", "calendar.book": "id:str name:str",
 "company.renamed": "from:str to:str src:str", "decision.done": "id:str outcome:str name:str? by:str?",
 "decision.needed": "id:str source:str? title:str? body:str?", "engine.connected": "id:str name:str", "group.created": "name:str",
 "huddle.end": "hid:str src:str?", "huddle.start": "where:str hid:str ppl:list ags:list src:str", "inbox.reply": "id:str to:str",
 "job.cancelled": "id:str", "job.created": "id:str wo:str? from:str? n:int?", "job.failed": "id:str",
 "meeting.end": "id:str name:str", "meeting.join": "id:str name:str plat:str", "meeting.notetaker": "id:str",
 "message.post": "group:str", "policy.block": "id:str rule:str", "reaction.add": "", "record.blocked": "reason:str label:str",
 "record.discard": "steps:int", "record.mic": "on:bool", "record.start": "at:num", "record.step": "label:str index:int",
 "record.stop": "steps:int seconds:num? discarded:bool?", "setting.changed": "key:str from:scalar|null to:scalar src:str",
 "setup.done": "path:str workspace:str airgap:bool values:obj done:list skipped:list written:list",
 "store.installed": "id:str name:str", "verify.fail": "id:str", "verify.pass": "id:str name:str?", "window.resize": "id:str w:int h:int",
 "work.started": "id:str name:str?", "worker.click": "id:str", "worker.done": "id:str", "worker.handback": "id:str",
 "worker.held": "id:str effect:str", "worker.released": "id:str", "worker.started": "id:str name:str",
 "worker.step": "id:str index:int total:int label:str", "worker.takeover": "id:str",
 "workflow.created": "id:str name:str steps:list", "workflow.run": "id:str name:str",
 "workflow.scheduled": "id:str when:str|null next:str|null", "workspace.mode": "mode:str src:str",
 "workspace.switch": "name:str from:str index:int",
}
FIELDS = {k: dict(x.split(":") for x in v.split()) for k, v in F.items()}
b = M / "tools/build_data.py"; t = b.read_text()
i, j = t.index("REQ = {"), t.index('dump = json.load')
t = t[:i] + "FIELDS = " + json.dumps(FIELDS, sort_keys=True) + "\n" + (
 'assert set(FIELDS) == set(table), sorted(set(FIELDS) ^ set(table))\n'
 'for n, v in table.items():\n'
 '    v["fields"] = FIELDS[n]; v["required"] = [k for k, t in FIELDS[n].items() if not t.endswith("?")]\n') + t[j:]
# ---- 2. settings defaults (trunk open slot 2) ----------------------------------------------------
t = t.replace('settings = []\n', 'settings = []\nmd = {x["key"]: x["value"] for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mockup_defaults.json")))}\n'
              '# Demo identity in the mockup is not a product default.\nOVERRIDE = {"me.name": "", "me.email": ""}\n')
t = t.replace('"owner": owner, "held"', '"default": OVERRIDE.get(d["key"], md[d["key"]]), "lock": None,\n                     "owner": owner, "held"')
b.write_text(t)
# rewrite the data files with the same rules (identical to what build_data.py produces)
ev = json.loads((M/"aurora_contracts/data/events.json").read_text())
for n, v in ev.items():
    v["fields"] = FIELDS[n]; v["required"] = [k for k, x in FIELDS[n].items() if not x.endswith("?")]
st = json.loads((M/"aurora_contracts/data/settings.json").read_text())
md = {x["key"]: x["value"] for x in json.loads((M/"tools/mockup_defaults.json").read_text())}
for s in st:
    s["default"] = "" if s["key"] in ("me.name", "me.email") else md[s["key"]]; s["lock"] = None
for name, obj in (("events.json", ev), ("settings.json", st)):
    (M/"aurora_contracts/data"/name).write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n")

sub("aurora_contracts/events.py", 'class BadEvent(Exception):\n    pass\n', '''class BadEvent(Exception):
    pass

TYPES = {"str": (str,), "int": (int,), "num": (int, float), "bool": (bool,), "list": (list,),
         "obj": (dict,), "scalar": (str, int, float, bool)}

def _fits(value, spec):
    spec = spec.rstrip("?")
    if spec.endswith("|null"):
        if value is None:
            return True
        spec = spec[:-5]
    if isinstance(value, bool) and spec in ("int", "num"):
        return False
    return isinstance(value, TYPES[spec])

def check_payload(event_type, data):
    """Raise BadEvent unless data has every required field, no unknown field, and the right types."""
    spec = CATALOG.get(event_type)
    if spec is None:
        raise BadEvent("not in the event contract: %s" % event_type)
    fields = spec["fields"]
    missing = [k for k in spec["required"] if k not in data]
    if missing:
        raise BadEvent("%s lacks %s" % (event_type, missing))
    unknown = sorted(k for k in data if k not in fields)
    if unknown:
        raise BadEvent("%s has no field %s" % (event_type, unknown))
    wrong = sorted(k for k, v in data.items() if not _fits(v, fields[k]))
    if wrong:
        raise BadEvent("%s has the wrong type in %s" % (event_type, wrong))
''')
sub("aurora_contracts/events.py", '''        missing = [k for k in spec["required"] if k not in data]
        if missing:
            raise BadEvent("%s lacks %s" % (event_type, missing))
''', '''        check_payload(event_type, data)
''')
# adapters emit the mockup's admin.action shape
sub("aurora_contracts/adapters/base.py", 'data={"component": self.component, "op": op_name})',
    'data={"cat": self.component, "act": op_name, "obj": str(args.get(op.params[0], "")) if op.params else ""})')

# ---- settings: default, get, reset, lock record --------------------------------------------------
S = "aurora_contracts/settings.py"
sub(S, "self.ledger, self.writers, self.values, self.locks, self.history = ledger, writers, {}, {}, []",
       "self.ledger, self.writers, self.values, self.locks, self.history = ledger, writers, {}, {}, []   # locks: key -> {value, by}")
sub(S, '''        previous = self.locks.pop(key, None)
        try:
            self.set(key, p, value, desktop)
        except Exception:
            if previous is not None:
                self.locks[key] = previous
            raise
        self.locks[key] = value
''', '''        previous = self.locks.pop(key, None)
        try:
            self.set(key, p, value, desktop)
        except Exception:
            if previous is not None:
                self.locks[key] = previous
            raise
        self.locks[key] = {"value": value, "by": p.id}

    def get(self, key, p, desktop=None):
        """The locked value, else this slot's value, else the default."""
        s = CATALOG.get(key)
        if s is None:
            raise perm.Refused("unknown setting: %s" % key)
        if p is None or not p.authenticated:
            raise perm.Refused("not signed in")
        if key in self.locks:
            return self.locks[key]["value"]
        scope = s["scope"]
        if scope == "desktop":
            where = desktop or (key.split(".")[1] if key.startswith("desk.") else "")
        else:
            where = p.id if scope in ("me", "device") else "workspace"
        return self.values.get((key, where), s["default"])

    def reset(self, key, p, desktop=None):
        if key not in CATALOG:
            raise perm.Refused("unknown setting: %s" % key)
        return self.set(key, p, CATALOG[key]["default"], desktop)

    def schema(self, key):
        """The catalog entry with its live lock record."""
        return dict(CATALOG[key], lock=self.locks.get(key))

    def dump(self):
        """Everything that must survive a restart, as JSON-safe data."""
        return {"values": [[k, w, v] for (k, w), v in sorted(self.values.items())], "locks": self.locks}

    def load(self, saved):
        unknown = [k for k in saved["locks"] if k not in CATALOG]
        if unknown:
            raise perm.Refused("unknown setting: %s" % unknown)
        self.values = {(k, w): v for k, w, v in saved["values"]}
        self.locks = {k: dict(v) for k, v in saved["locks"].items()}
''')
sub(S, '''        if key in self.locks and not (admin and value == self.locks[key]):
            raise perm.Refused("locked by an admin")''', '''        # only a workspace Owner or Admin changes a locked value; a desktop delegate does not
        if key in self.locks and p.role not in ("Owner", "Admin"):
            raise perm.Refused("locked by an admin")''')
sub(S, '''        old = self.values.get(slot)
        self.values[slot] = value''', '''        old = self.values.get(slot)
        was = self.locks[key]["value"] if key in self.locks else (old if old is not None else s["default"])
        self.values[slot] = value
        if key in self.locks:
            self.locks[key] = {"value": value, "by": p.id}''')
sub(S, 'data={"key": key, "value": value})', 'data={"key": key, "from": was, "to": value, "src": "settings"})')

# ---- 3. NeMo and LiveKit agents adapters from E0034, on the E0033 refusal type -------------------
(M/"aurora_contracts/adapters/nemo.py").write_text('''"""NeMo Guardrails input screening (from E0034). Only an explicit True passes; an error blocks."""
from .. import permissions as perm

def screen(text, rail):
    try:
        ok = rail(text)
    except Exception:
        ok = False
    if ok is not True:
        raise perm.Refused("input blocked by screening")
    return text
''')
(M/"aurora_contracts/adapters/livekit_agents.py").write_text('''"""LiveKit agents framework (from E0034): the local inference package is never installed."""
from .. import permissions as perm

BLOCKED = ("livekit-local-inference",)

def check_packages(names):
    bad = [n for n in names if n.lower().replace("_", "-") in BLOCKED]
    if bad:
        raise perm.Refused("blocked package: %s" % bad)
    return list(names)
''')
# ---- 4. signed-in caller (trunk open slot 4) ------------------------------------------------------
(M/"aurora_contracts/identity.py").write_text('''"""Front door: a token becomes a Principal, or the call stops here. HMAC stands in for Keycloak's
signed JWT (RS256); the real Keycloak check is not run here."""
import base64, hashlib, hmac, json
from . import permissions as perm

def _sig(body, key):
    return hmac.new(key, body.encode(), hashlib.sha256).hexdigest()

def issue(claims, key):
    body = base64.urlsafe_b64encode(json.dumps(claims, sort_keys=True).encode()).decode()
    return body + "." + _sig(body, key)

def authenticate(token, key, now):
    if not token or token.count(".") != 1:
        raise perm.Refused("not signed in")
    body, sig = token.split(".")
    if not hmac.compare_digest(sig.encode(), _sig(body, key).encode()):
        raise perm.Refused("forged token")
    c = json.loads(base64.urlsafe_b64decode(body))
    if now >= c["exp"]:
        raise perm.Refused("token expired")
    return perm.Principal(c["sub"], c["role"], desktops=frozenset(c.get("desktops", ())),
                          clearance=c.get("clearance", "internal"))
''')
# tests that assumed the old shapes
sub("tests/test_settings.py", 'assert s.locks["me.sound"] is True', 'assert s.locks["me.sound"]["value"] is True')
