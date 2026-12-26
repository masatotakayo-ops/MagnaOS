import pytest
from aurora_contracts import permissions as perm
from aurora_contracts.ask import Ask
from aurora_contracts.settings import Settings

def seen(ledger, s):
    """(sources in the ledger events, sources in history)"""
    ev = [e["data"]["src"] for e in ledger.events if e["type"] == "setting.changed"]
    return ev, [h[4] for h in s.history]

def test_each_way_of_changing_a_setting_names_its_source(ledger, owner, member):
    s = Settings(ledger, {}, personal=True)
    n = s.set("me.sound", member, False)          # the settings app
    Ask(s).request("turn on quiet hours", member) # a request in words
    s.undo(n, member)                             # an undo
    s.lock("me.quiet", owner, False)              # a policy
    ev, hist = seen(ledger, s)
    assert ev == hist == ["settings", "ask", "undo", "admin"]

@pytest.mark.parametrize("claim", ["admin", "undo", "lock", "unlock", "", None])
def test_a_caller_cannot_claim_a_source_it_did_not_use(claim, ledger, member):
    s = Settings(ledger, {}, personal=True)
    with pytest.raises(perm.Refused):
        s.set("me.sound", member, False, src=claim)
    assert not ledger.events and not s.history and not s.values
