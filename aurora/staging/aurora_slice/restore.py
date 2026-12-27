"""Rebuild a slice from its signed Ledger after the process died (open slot). State comes only from the
Ledger's state entries; what already happened outside is read from the component, never assumed."""
import itertools
from aurora_contracts import permissions as perm
from aurora_contracts.job import Job, Step

def table(state, name):
    head = name + "["
    return {k[len(head):-1]: v for k, v in state.items() if k.startswith(head)}

def who(d):
    return perm.Principal(**{k: frozenset(v) if k in ("desktops", "admin_of", "grants") else v for k, v in d.items()})

def job(state, jid, ledger):
    j = Job.__new__(Job)
    pre = "job%s." % jid
    d = {k[len(pre):]: v for k, v in state.items() if k.startswith(pre)}
    d.update(agents=tuple(d["agents"]), engines=tuple(d["engines"]), steps=[Step(**s) for s in d["steps"]],
             ledger=ledger)
    j.__dict__.update(d)
    return j

def load(s, state):
    """Put the recorded state back into the fresh objects of s."""
    s.gate.pending.update(table(state, "gate.pending"))
    s.gate._approved.update({k: tuple(v) for k, v in table(state, "gate._approved").items()})
    used = [int(e["data"]["id"][1:]) for e in s.ledger.events if e["type"] == "decision.needed"]
    used += [int(k[1:]) for k in list(s.gate.pending) + list(table(state, "slice.doing"))]
    s.gate._n = itertools.count(max(used, default=0) + 1)
    if not s.shared_settings:            # a shared holder restores itself; an old copy here must not win
        s.settings.values.update({tuple(k.split("|")): v for k, v in table(state, "settings.values").items()})
        s.settings.locks.update({tuple(k.split("|")): v for k, v in table(state, "settings.locks").items()})
        s.settings.history[:] = state.get("settings.history", [])
    s.words.done.update(table(state, "ask.done"))
    s.board.decide.update(state.get("board.decide", {}))     # the board is recorded whole
    s.board.evidence.update(state.get("board.evidence", {}))
    s.board.announced.update(state.get("board.announced", []))
    s.plan.update(table(state, "slice.plan"))
    s.then.update(table(state, "slice.then"))
    s.doing.update(table(state, "slice.doing"))
    s.caps.update(table(state, "slice.caps"))
