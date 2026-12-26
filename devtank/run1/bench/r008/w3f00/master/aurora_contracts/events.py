"""Event contract: a closed catalog, one envelope, and a hash-chained signed ledger."""
import hashlib, hmac, json, math, os

with open(os.path.join(os.path.dirname(__file__), "data", "events.json")) as f:
    CATALOG = json.load(f)          # type -> {sound, visual, source, required}

FIELDS = ("seq", "type", "ts", "actor", "desktop", "job", "data", "prev", "sig")

class BadEvent(Exception):
    pass

TYPES = {"str": (str,), "int": (int,), "num": (int, float), "bool": (bool,), "list": (list,),
         "strs": (list,), "obj": (dict,), "scalar": (str, int, float, bool)}

def _signable(v):
    """Only what has one JSON form can be signed: finite numbers, string keys, plain containers."""
    if v is None or isinstance(v, (str, int)):
        return True
    if isinstance(v, float):
        return math.isfinite(v)
    if isinstance(v, (list, tuple)):
        return all(_signable(x) for x in v)
    return isinstance(v, dict) and all(isinstance(k, str) and _signable(x) for k, x in v.items())

def _fits(value, spec):
    spec = spec.rstrip("?")
    if spec.endswith("|null"):
        if value is None:
            return True
        spec = spec[:-5]
    if isinstance(value, bool) and spec in ("int", "num"):
        return False
    if not isinstance(value, TYPES[spec]) or not _signable(value):
        return False
    return spec != "strs" or all(isinstance(x, str) for x in value)

def check_payload(event_type, data):
    """Raise BadEvent unless data has every required field, no unknown field, and the right types."""
    spec = CATALOG.get(event_type)
    if spec is None:
        raise BadEvent("not in the event contract: %s" % event_type)
    if not isinstance(data, dict):
        raise BadEvent("%s data is an object" % event_type)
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
        data = data or {}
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
