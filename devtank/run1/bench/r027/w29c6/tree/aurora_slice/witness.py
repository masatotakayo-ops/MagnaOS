"""A head witness kept OUTSIDE the slice's folder, with its own key (the gate's second key).

The Work Ledger alone cannot tell an older signed head from the newest, and whoever holds ledger.key can
write a history that verifies. The witness notes (count, head) after every entry, signs the note with a
key the ledger never sees, and only moves forward. Set AURORA_WITNESS=DIR to use it. In this slice it is a
file in the same user account: a MOCK of a witness on another machine or account, which it must be."""
import json, os
from . import ed25519

class Witness:
    def __init__(self, folder):
        os.makedirs(folder, exist_ok=True)
        key = os.path.join(folder, "witness.key")
        if not os.path.exists(key):
            if os.path.exists(os.path.join(folder, "heads.jsonl")):
                raise ValueError("witness notes without their key")
            with os.fdopen(os.open(key, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as f:
                f.write(os.urandom(32))
        with open(key, "rb") as f:
            self._secret = f.read()
        self.pub = ed25519.public(self._secret)
        self.path = os.path.join(folder, "heads.jsonl")
        self.notes = self._read()

    def _read(self):
        notes = []
        if os.path.exists(self.path):
            with open(self.path) as f:
                for line in f:
                    n = json.loads(line)
                    sig = bytes.fromhex(n.pop("sig"))
                    if not ed25519.verify(self.pub, json.dumps(n, sort_keys=True).encode(), sig) \
                            or n["count"] != len(notes) + 1:
                        raise ValueError("witness notes were changed")
                    notes.append(n)
        return notes

    def note(self, count, head):
        """Only the next count. A second history for a count already seen is refused."""
        if count <= len(self.notes):
            if self.notes[count - 1]["head"] != head:
                raise ValueError("witness: another history at entry %d" % count)
            return
        if count != len(self.notes) + 1:
            raise ValueError("witness: entry %d skips past %d" % (count, len(self.notes) + 1))
        n = {"count": count, "head": head}
        line = dict(n, sig=ed25519.sign(self._secret, json.dumps(n, sort_keys=True).encode(), self.pub).hex())
        with open(self.path, "a") as f:
            f.write(json.dumps(line, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())
        self.notes.append(n)

    def problems(self, hashes):
        """hashes[i] is the hash of ledger entry i. One entry ahead is allowed: a kill before the note."""
        have, seen = len(hashes), len(self.notes)
        if have < seen:
            return ["rolled back: ledger has %d entries, the witness saw %d" % (have, seen)]
        if have > seen + 1:
            return ["ledger has %d entries, the witness saw only %d" % (have, seen)]
        for i, n in enumerate(self.notes):
            if n["head"] != hashes[i]:
                return ["entry %d is not the one the witness saw" % i]
        return []
