"""Law: a yes or a no by a signed-in caller ends in exactly one Ledger answer, either decision.done or
one approve.refused / deny.refused. A refusal changes nothing else."""
import json
import pytest
from aurora_contracts import permissions as perm
from aurora_contracts.job import BadMove
from aurora_slice import core
from aurora_slice.__main__ import person
from aurora_slice.ledger import check_folder

P = frozenset({"plant"})
def who(id, role, desktops=P, **kw):
    return perm.Principal(id, role, desktops=desktops, **kw)

OUTSIDERS = [who("mo", "Member"), who("vic", "Viewer"), who("gus", "Guest", expires=4e9),
             who("fin", "Admin", frozenset({"finance"})), who("bot", "Member", kind="agent", owner="lena"),
             who("ghost", "Admin", authenticated=False)]
JUNK = ["D999", "D1; DROP", "x" * 5000, None, 7, ["D1"], {"id": "D1"}]
SENTENCES = ["approve start the worker", "start the worker", "approve the send", "approve D999", "deny D999",
             "do not send it", "send it to nowhere"]

def held(tmp_path):
    s = core.Slice(core.load_story(), str(tmp_path))
    me = person(s.story)
    s.ask(s.story["request"], me)
    (item,) = s.board.decide
    return s, me, item

def picture(s):
    return json.dumps([s.board.decide, {j: x.state for j, x in s.jobs.items()}, s.buzz_mock.log, s.caps], sort_keys=True, default=str)

def one_refusal(s, act, attempt, actor):
    before, n = picture(s), len(s.ledger.feed())
    try:
        attempt()
    except (perm.Refused, BadMove, TypeError):
        pass
    else:
        raise AssertionError("accepted")
    new = s.ledger.feed()[n:]
    assert [(e["type"], e["data"]["act"], e["actor"]) for e in new] == [("admin.action", act, actor)], new
    assert picture(s) == before
    return new[0]

def test_every_refused_attempt_leaves_one_entry_and_changes_nothing(tmp_path):
    s, me, item = held(tmp_path)
    count = 0
    for p in OUTSIDERS:
        for verb in ("approve", "deny"):
            e = one_refusal(s, verb + ".refused", lambda: getattr(s, verb)(item, p), p.id)
            assert (e["job"], e["data"]["obj"], e["desktop"]) == ("J1", item, "plant")
            count += 1
    for bad in JUNK:
        for verb in ("approve", "deny"):
            e = one_refusal(s, verb + ".refused", lambda: getattr(s, verb)(bad, me), me.id)
            assert e["data"]["obj"] == ("D999" if bad == "D999" else "unnamed")   # caller text is not copied
            count += 1
    for p in OUTSIDERS:
        for text in SENTENCES:
            verb = "deny" if text.startswith(("deny", "do not")) else "approve"
            one_refusal(s, verb + ".refused", lambda: s.say(text, p), p.id)
            count += 1
    assert count == 68 and s.ledger.check() and check_folder(str(tmp_path), state=True)[0] == []
    again = core.Slice(core.load_story(), str(tmp_path))      # the refusals are on disk, the item is still open
    assert sum(e["data"].get("act") in core.REFUSED for e in again.ledger.feed()) == count and item in again.board.decide

@pytest.mark.parametrize("verb", ["approve", "deny"])
def test_an_accepted_answer_is_one_decision_and_a_second_try_is_one_refusal(tmp_path, verb):
    s, me, item = held(tmp_path)
    n = len(s.ledger.feed())
    getattr(s, verb)(item, me)
    new = [e for e in s.ledger.feed()[n:] if e["type"] == "decision.done" or e["data"].get("act") in core.REFUSED]
    assert [e["type"] for e in new] == ["decision.done"]
    one_refusal(s, verb + ".refused", lambda: getattr(s, verb)(item, me), me.id)

def test_an_unrelated_sentence_that_is_refused_is_not_called_an_approval(tmp_path):
    s, me, _ = held(tmp_path)
    n = len(s.ledger.feed())
    with pytest.raises(perm.Refused):
        s.say("make the roof blue", OUTSIDERS[1])
    assert not [e for e in s.ledger.feed()[n:] if e["data"].get("act") in core.REFUSED]

def test_a_door_refusal_is_recorded_only_for_a_yes_or_a_no(tmp_path):
    s, _, item = held(tmp_path)
    fin = OUTSIDERS[3]
    for path, body, act in [("/decide", {"id": item, "decision": "approve"}, "approve.refused"),
                            ("/decide", {"id": item, "decision": "deny"}, "deny.refused"),
                            ("/say", {"text": "approve %s" % item}, "approve.refused")]:
        n = len(s.ledger.feed())
        s.turned_away(path, body, fin)
        assert [(e["data"]["act"], e["actor"], e["job"]) for e in s.ledger.feed()[n:]] == [(act, "fin", "J1")]
    n = len(s.ledger.feed())
    for path, body in [("/decide", {"id": item, "decision": "maybe"}), ("/say", {"text": "status"}), ("/ask", {"text": "approve D1"})]:
        s.turned_away(path, body, fin)
    assert len(s.ledger.feed()) == n and item in s.board.decide
