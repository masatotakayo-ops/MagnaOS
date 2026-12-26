"""Event contract: a closed catalog, one envelope, and a hash-chained signed ledger."""
import hashlib, hmac, json, os

with open(os.path.join(os.path.dirname(__file__), "data", "events.json")) as f:
    CATALOG = json.load(f)          # type -> {sound, visual, source, required}

with open(os.path.join(os.path.dirname(__file__), "data", "payloads.json")) as f:
    PAYLOADS = json.load(f)         # type -> alternative shapes; {field or field?: type}

FIELDS = ("seq", "type", "ts", "actor", "desktop", "job", "data", "prev", "sig")

class BadEvent(Exception):
    pass

def _is(kind, v):
    if kind.endswith("|null"):
        return v is None or _is(kind[:-5], v)
    if kind == "json":
        try:
            json.dumps(v, allow_nan=False)
        except (TypeError, ValueError):
            return False
        return True
    if kind == "str":
        return isinstance(v, str)
    if kind == "bool":
        return isinstance(v, bool)
    if kind == "int":
        return isinstance(v, int) and not isinstance(v, bool)
    if kind == "num":
        return type(v) in (int, float) and v - v == 0      # no NaN, no infinity
    if kind == "strs":
        return isinstance(v, list) and all(isinstance(x, str) for x in v)
    if kind == "obj":
        return isinstance(v, dict) and _is("json", v)
    return False

def check_payload(event_type, data):
    """Raise BadEvent unless data matches one shape: all required fields, no others, right types."""
    why = []
    for shape in PAYLOADS[event_type]:
        fields = {k.rstrip("?"): t for k, t in shape.items()}
        bad = ["lacks " + k for k in shape if not k.endswith("?") and k not in data]
        bad += ["has unknown " + str(k) for k in data if k not in fields]
        bad += ["%s is not %s" % (k, fields[k]) for k in data if k in fields and not _is(fields[k], data[k])]
        if not bad:
            return
        why.append(", ".join(bad))
    raise BadEvent("%s %s" % (event_type, " | or: ".join(why)))

def plays(event_type, quiet=False):
    """The sound to play, or None. Quiet hours mute all but decision.needed."""
    s = CATALOG[event_type]["sound"]
    return s if not quiet or event_type == "decision.needed" else None

def _body(e):
    return json.dumps({k: e[k] for k in FIELDS if k != "sig"}, sort_keys=True).encode()

class Ledger:
    """sign/verify are injected: Buzz signing keys in production, HMAC in tests."""
    def __init__(self, sign, verify):
        self.sign, self.verify, self.events = sign, verify, []

    def emit(self, event_type, actor, desktop, job=None, data=None, ts=0.0):
        spec = CATALOG.get(event_type)
        if spec is None:
            raise BadEvent("not in the event contract: %s" % event_type)
        data = {} if data is None else data
        if not isinstance(data, dict):
            raise BadEvent("%s payload is not an object" % event_type)
        check_payload(event_type, data)
        if not actor:
            raise BadEvent("every event names who acted")
        e = {"seq": len(self.events), "type": event_type, "ts": ts, "actor": actor,
             "desktop": desktop, "job": job, "data": data,
             "prev": self._hash(self.events[-1]) if self.events else ""}
        e["sig"] = self.sign(actor, _body(e))
        self.events.append(e)
        return e

    @staticmethod
    def _hash(e):
        return hashlib.sha256(_body(e) + e["sig"].encode()).hexdigest()

    def check(self, head=None):
        """True when nothing was changed, removed, or reordered. head catches truncation."""
        prev = ""
        for i, e in enumerate(self.events):
            if e["seq"] != i or e["prev"] != prev or not self.verify(e["actor"], _body(e), e["sig"]):
                return False
            prev = self._hash(e)
        return head is None or prev == head

    def head(self):
        return self._hash(self.events[-1]) if self.events else ""

def hmac_keys(secret=b"test"):
    def sign(actor, body):
        return hmac.new(secret + actor.encode(), body, hashlib.sha256).hexdigest()
    return sign, lambda a, b, s: hmac.compare_digest(sign(a, b), s)
