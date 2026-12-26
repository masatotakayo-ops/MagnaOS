import pytest
from aurora_contracts import permissions as perm
from aurora_contracts.ask import Ask, intent
from aurora_contracts.settings import OWNERS, Settings

def make(ledger, **kw):
    s = Settings(ledger, {}, personal=True, **kw)
    return s, Ask(s)

def changed(ledger):
    return [(e["data"]["key"], e["data"]["from"], e["data"]["to"], e["data"]["src"])
            for e in ledger.events if e["type"] == "setting.changed"]

def test_ask_turns_on_quiet_hours_at_10_pm_then_undoes_it(ledger, member):
    s, ask = make(ledger)
    s.set("me.quietFrom", member, 1200)
    made = ask.request("Turn on quiet hours at 10 pm.", member)
    assert s.get("me.quiet", member) is True and s.get("me.quietFrom", member) == 1320
    assert [s.history[n][4] for n in made] == ["ask", "ask"] and s.history[0][4] == "settings"
    assert changed(ledger)[1:] == [("me.quietFrom", 1200, 1320, "ask"), ("me.quiet", False, True, "ask")]
    ask.undo(member)
    assert s.get("me.quiet", member) is False and s.get("me.quietFrom", member) == 1200
    assert [c[3] for c in changed(ledger)[3:]] == ["ask", "ask"]
    with pytest.raises(perm.Refused):
        ask.undo(member)

def test_words_it_reads():
    assert intent("please turn quiet hours on from 22:30 until 7 am") == [
        ("me.quietFrom", 1350), ("me.quietTo", 420), ("me.quiet", True)]
    assert intent("turn on quiet hours at 12 am")[0] == ("me.quietFrom", 0)
    assert intent("switch off quiet hours") == [("me.quiet", False)]
    assert intent("turn off sound effects") == [("me.sound", False)]

@pytest.mark.parametrize("text", [
    "turn on quiet hours at 10", "turn on quiet hours at 25:00", "turn on quiet hours at 13 pm",
    "turn off quiet hours at 10 pm", "turn off cloud models", "do not turn on quiet hours",
    "turn on quiet hours at 10 pm and delete my files", "turn off five-question safety gate"])
def test_unclear_or_forbidden_requests_change_nothing(text, ledger, owner):
    s, ask = make(ledger)
    with pytest.raises(perm.Refused):
        ask.request(text, owner)
    assert not s.values and not ledger.events

def test_all_or_nothing(ledger, owner, member):
    s, ask = make(ledger)
    s.lock("me.quiet", owner, False)
    before = len(ledger.events)
    with pytest.raises(perm.Refused):
        ask.request("turn on quiet hours at 10 pm", member)
    assert not s.values.get(("me.quietFrom", "mo")) and len(ledger.events) == before
    s.unlock("me.quiet", owner)
    ask.request("turn on quiet hours at 10 pm", member)
    s.set("me.quietFrom", member, 60)                  # changed later, on the Settings screen
    with pytest.raises(perm.Refused):
        ask.undo(member)
    assert s.get("me.quiet", member) is True

def test_a_write_that_fails_midway_is_rolled_back(ledger, member):
    s, ask = make(ledger)
    real = s.set
    def flaky(key, *a, **k):
        if key == "me.quiet":
            raise OSError("disk full")
        return real(key, *a, **k)
    s.set = flaky
    with pytest.raises(OSError):
        ask.request("turn on quiet hours at 9 pm", member)
    assert s.get("me.quietFrom", member) == 1320 and not ask.done
    assert changed(ledger)[-1] == ("me.quietFrom", 1260, 1320, "ask")

def test_only_a_signed_in_person(ledger):
    s, ask = make(ledger)
    bot = perm.Principal("bot", "Member", kind="agent", owner="mo")
    for who in (bot, None):
        with pytest.raises(perm.Refused):
            ask.request("turn on quiet hours", who)
    s.set("me.sound", perm.Principal("mo", "Member"), False)
    with pytest.raises(perm.Refused):
        s.set("me.sound", perm.Principal("mo", "Member"), True, src="evolve")
    for bad in (-1, 1440):
        with pytest.raises(perm.Refused):
            s.set("me.quietFrom", perm.Principal("mo", "Member"), bad)
    assert not ledger.events[1:]
