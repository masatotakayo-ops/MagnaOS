"""The Work Ledger of the slice: the contract's hash chain, signed with Ed25519, kept on disk, and
carrying every state change, not only the events the interface plays.

The contract events stay as they are. Beside them the ledger holds entries of type "ledger.state":
what changed in every watched object since the last one. Replaying them must give the live state."""
import hashlib, json, os, threading, time
from dataclasses import fields, is_dataclass
from aurora_contracts import events, permissions as perm
from . import ed25519
from .witness import Witness

STATE = "ledger.state"
# wiring between objects, never state of its own
WIRING = {"ledger", "adapter", "transport", "gate", "save", "parts", "by_name", "settings", "job", "who", "hover", "_n"}

def encode(v):
    if v is None or isinstance(v, (bool, int, float, str)):
        return v
    if isinstance(v, dict):
        return {("|".join(map(str, k)) if isinstance(k, tuple) else str(k)): encode(x) for k, x in v.items()}
    if isinstance(v, (set, frozenset)):
        return sorted((encode(x) for x in v), key=json.dumps)
    if isinstance(v, (list, tuple)):
        return [encode(x) for x in v]
    if is_dataclass(v):
        return {f.name: encode(getattr(v, f.name)) for f in fields(v) if f.name not in WIRING}
    raise TypeError("state the ledger cannot record: %r" % type(v))

def flatten(name, obj):
    """Every attribute of the object, so a new field cannot be forgotten. Dicts split by key."""
    out = {}
    for attr, v in vars(obj).items():
        if attr in WIRING or callable(v):
            continue
        if isinstance(v, dict):
            out["%s.%s" % (name, attr)] = {}
            for k, x in encode(v).items():
                out["%s.%s[%s]" % (name, attr, k)] = x
        else:
            out["%s.%s" % (name, attr)] = encode(v)
    return out

def files(root):
    """What is on disk under a folder a worker or a tool writes to: path -> sha256."""
    out = {}
    for base, _dirs, names in os.walk(root):
        for n in names:
            path = os.path.join(base, n)
            with open(path, "rb") as f:
                out[os.path.relpath(path, root)] = hashlib.sha256(f.read()).hexdigest()
    return out

def replay(entries):
    state = {}
    for e in entries:
        if e["type"] == STATE:
            state.update(e["data"]["set"])
            for k in e["data"]["del"]:
                state.pop(k, None)
    return state

class WorkLedger(events.Ledger):
    def __init__(self, folder, record=True):
        """Opens an existing ledger only after it verifies. record=False is the baseline: events only."""
        os.makedirs(folder, exist_ok=True)
        self.folder, self.record = folder, record
        key = os.path.join(folder, "ledger.key")
        self.path = os.path.join(folder, "ledger.jsonl")
        if not os.path.exists(key):
            if os.path.exists(self.path):
                raise events.BadEvent("ledger without its key: refusing to start a second signer")
            with os.fdopen(os.open(key, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as f:
                f.write(os.urandom(32))
            with open(os.path.join(folder, "ledger.pub"), "w") as f:
                f.write(ed25519.public(open(key, "rb").read()).hex())
        secret = open(key, "rb").read()
        pub = ed25519.public(secret)
        super().__init__(lambda actor, body: ed25519.sign(secret, body, pub).hex(),
                         lambda actor, body, sig: ed25519.verify(pub, body, bytes.fromhex(sig)))
        self._secret, self._pub = secret, pub
        if os.path.exists(self.path):
            problems, self.events = check_folder(folder)
            if problems and behind_by_one(folder, self.events, problems):
                problems = []        # killed between the line and the head: the line is signed and chained
            if problems:
                raise events.BadEvent("ledger does not verify: %s" % problems[0])
        where = os.environ.get("AURORA_WITNESS")
        self.witness = Witness(where) if where else None
        if self.witness:
            hashes = [self._hash(e) for e in self.events]
            problems = self.witness.problems(hashes)
            if problems:
                raise events.BadEvent("ledger does not match its witness: %s" % problems[0])
            for n, h in enumerate(hashes, 1):
                self.witness.note(n, h)
        self.watched, self._last = {}, replay(self.events)
        self.lock, self.depth, self.silent = threading.RLock(), 0, []

    # ---- writing
    def _append(self, e):
        with open(self.path, "a") as f:
            f.write(json.dumps(e, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())
        head = {"count": len(self.events), "head": self.head()}
        head["sig"] = ed25519.sign(self._secret, json.dumps(head, sort_keys=True).encode(), self._pub).hex()
        with open(os.path.join(self.folder, "head.json.tmp"), "w") as f:
            json.dump(head, f)
        os.replace(os.path.join(self.folder, "head.json.tmp"), os.path.join(self.folder, "head.json"))
        if self.witness:
            self.witness.note(head["count"], head["head"])

    def emit(self, event_type, actor, desktop, job=None, data=None, ts=0.0):
        ts = ts or time.time()
        with self.lock:
            self.commit(actor, "before " + event_type)     # the change is on record before its event
            e = super().emit(event_type, actor, desktop, job=job, data=data, ts=ts)
            self._append(e)
            return e

    def snapshot(self):
        out = {}
        for name, source in self.watched.items():
            out.update(source())
        return out

    def commit(self, by, op):
        with self.lock:
            if not self.record:
                return
            now = self.snapshot()
            # a watched name that has no source in this process (after a restart) is left as recorded
            gone = [k for k in self._last if k not in now and k.split(".")[0] in self.watched]
            changed = {k: v for k, v in now.items() if k not in self._last
                       or json.dumps(self._last[k], sort_keys=True) != json.dumps(v, sort_keys=True)}
            if not changed and not gone:
                return
            e = {"seq": len(self.events), "type": STATE, "ts": time.time(), "actor": by or "aurora", "desktop": "workspace",
                 "job": None, "data": {"op": op, "set": changed, "del": gone},
                 "prev": self._hash(self.events[-1]) if self.events else ""}
            e["sig"] = self.sign(e["actor"], events._body(e))
            self.events.append(e)
            self._append(e)
            self._last.update(json.loads(json.dumps(changed)))
            for k in gone:
                del self._last[k]

    def feed(self):
        """What the interface gets: contract events only."""
        return [e for e in self.events if e["type"] != STATE]

    # ---- watching
    def watch(self, name, obj):
        """Record obj's state, and commit after every public method it has, also when the method raises."""
        if "." in name:
            raise ValueError("no dots in a watched name")
        self.watched[name] = (lambda: flatten(name, obj))
        for attr in dir(type(obj)):
            fn = getattr(obj, attr, None)
            if not attr.startswith("_") and callable(fn) and hasattr(fn, "__self__") and fn.__self__ is obj:
                setattr(obj, attr, self._wrap(name, attr, fn))
        self.commit("aurora", "watch " + name)
        return obj

    def watch_files(self, name, root):
        self.watched[name] = lambda: {"%s.file[%s]" % (name, k): v for k, v in files(root).items()}
        self.commit("aurora", "watch " + name)

    def _wrap(self, name, attr, fn):
        def run(*args, **kw):
            with self.lock:
                who = next((a.id for a in args if isinstance(a, perm.Principal)), None) \
                    or (args[0] if name.startswith("job") and args and isinstance(args[0], str) else "aurora")
                outer = self.depth == 0
                before = (self.snapshot(), len(self.events)) if outer and not self.record else None
                self.depth += 1
                try:
                    return fn(*args, **kw)
                finally:
                    self.depth -= 1
                    self.commit(who, "%s.%s" % (name, attr))
                    if before and self.snapshot() != before[0] and len(self.events) == before[1]:
                        self.silent.append("%s.%s" % (name, attr))
        return run

def _no_repeat(pairs):
    if len({k for k, _ in pairs}) != len(pairs):
        raise ValueError("a key is written twice")
    return dict(pairs)

def behind_by_one(folder, entries, problems):
    if len(problems) != 1 or not problems[0].startswith("head record says") or len(entries) < 2:
        return False
    head = json.load(open(os.path.join(folder, "head.json")))
    return (head["count"], head["head"]) == (len(entries) - 1, events.Ledger._hash(entries[-2]))

def check_folder(folder, pub=None, state=False):
    """(problems, entries). Needs only the public key. state=True also checks the files the story left:
    the live state dump and the worker files on disk."""
    problems, entries = [], []
    try:
        pub = bytes.fromhex(pub or open(os.path.join(folder, "ledger.pub")).read().strip())
        with open(os.path.join(folder, "ledger.jsonl")) as f:
            entries = [json.loads(line, object_pairs_hook=_no_repeat) for line in f]
        head = json.load(open(os.path.join(folder, "head.json")), object_pairs_hook=_no_repeat)
        sig = bytes.fromhex(head.pop("sig"))
        if not ed25519.verify(pub, json.dumps(head, sort_keys=True).encode(), sig):
            problems.append("head record: bad signature")
        prev = ""
        for i, e in enumerate(entries):
            if set(e) != set(events.FIELDS):
                problems.append("entry %d: fields changed" % i)
            elif e["seq"] != i or e["prev"] != prev:
                problems.append("entry %d: chain broken" % i)
            elif not ed25519.verify(pub, events._body(e), bytes.fromhex(e["sig"])):
                problems.append("entry %d: bad signature" % i)
            if problems:
                return problems, entries
            prev = events.Ledger._hash(e)
        if (head["count"], head["head"]) != (len(entries), prev):
            problems.append("head record says %d entries, file has %d" % (head["count"], len(entries)))
        if state:
            dump = json.load(open(os.path.join(folder, "state.json")))
            told = replay(entries)
            bad = sorted(k for k in set(told) | set(dump["state"]) if told.get(k, "<none>") != dump["state"].get(k, "<none>"))
            if bad:
                problems.append("state differs from the ledger at %s" % bad[:5])
            for name, root in dump["folders"].items():
                have = {"%s.file[%s]" % (name, k): v for k, v in files(root).items()}
                want = {k: v for k, v in told.items() if k.startswith(name + ".file[")}
                if have != want:
                    problems.append("files of %s differ from the ledger: %s" % (name, sorted(set(have.items()) ^ set(want.items()))[:2]))
    except (OSError, ValueError, KeyError, TypeError) as err:
        problems.append("unreadable: %s: %s" % (type(err).__name__, err))
    return problems, entries
