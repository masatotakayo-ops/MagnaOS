"""One Work Ledger for the workspace, over one chain per desktop.

The top chain holds two things and no desktop content: the settings that belong to no single desktop
(their one holder), and for each desktop how far its chain has come (entry count and digest). So a
desktop chain that is deleted, put back older, or rewritten no longer matches, and nobody has to read
one desktop to check another."""
import json, os
from aurora_contracts import permissions as perm, settings
from .ledger import WorkLedger, check_folder, replay
from .restore import table

FOLDER = "_workspace"           # no desktop can have this name (desktops.GROUP)

class Broken(OSError):
    """A desktop's history does not match the workspace's. A person must look; nothing is served."""

def mismatch(count, head, hashes):
    """Why a desktop chain (hashes of its entries) does not hold the anchored point, or None."""
    if len(hashes) < count:
        return "has %d entries, the workspace saw %d" % (len(hashes), count)
    if hashes[count - 1] != head:
        return "entry %d is not the one the workspace saw" % (count - 1)
    return None

def anchors_of(state):
    return table(state, "anchor.at")

class Workspace:
    def __init__(self, data):
        self.data = data
        self.ledger = WorkLedger(os.path.join(data, FOLDER))
        state = json.loads(json.dumps(replay(self.ledger.events)))
        self.at = anchors_of(state)
        self.settings = settings.Settings(self.ledger, {})
        self.settings.values.update({tuple(k.split("|")): v for k, v in table(state, "settings.values").items()})
        self.settings.locks = table(state, "settings.locks") if "settings.locks" in state else self.settings.locks
        self.settings.history[:] = state.get("settings.history", [])
        # both sources are in place before the first commit, or it would record them as deleted
        self.ledger.watched["anchor"] = lambda: {"anchor.at[%s]" % d: list(v) for d, v in self.at.items()}
        self.ledger.watch("settings", self.settings)

    def admit(self, desktop):
        """Before a desktop is opened: its chain on disk still holds what the workspace saw."""
        if desktop not in self.at:
            return
        folder = os.path.join(self.data, desktop)
        problems, entries = check_folder(folder)
        hashes = [self.ledger._hash(e) for e in entries]
        why = mismatch(*self.at[desktop], hashes)
        if why:
            raise Broken("desktop %s %s" % (desktop, why))

    def anchor(self, desktop, ledger):
        """Note how far the desktop's chain has come. Only forward. The desktop's lock is let go before
        the workspace's is taken, so an engine that reads a setting cannot deadlock with this."""
        with ledger.lock:
            count, head = len(ledger.events), ledger.head()
        with self.ledger.lock:
            if count > self.at.get(desktop, [0])[0]:
                self.at[desktop] = [count, head]
                self.ledger.commit("aurora", "anchor " + desktop)

def problems(data):
    """For the health command: the top chain verifies and every anchored desktop still holds its point."""
    folder = os.path.join(data, FOLDER)
    if not os.path.exists(os.path.join(folder, "ledger.jsonl")):
        return []
    # the top chain is read first: a desktop that grows meanwhile is still ahead of its anchor
    out, top = check_folder(folder)
    if out:
        return ["workspace ledger: %s" % out[0]]
    for desktop, (count, head) in sorted(anchors_of(replay(top)).items()):
        _bad, entries = check_folder(os.path.join(data, desktop))
        why = mismatch(count, head, [WorkLedger._hash(e) for e in entries])
        if why:
            out.append("desktop %s %s" % (desktop, why))
    return out
