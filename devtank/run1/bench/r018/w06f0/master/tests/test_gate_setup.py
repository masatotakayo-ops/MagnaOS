"""The two set-up effects (Buzz group, budget raise) meet the safety gate. Runs without the stack."""
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import core, workspace
from aurora_slice.__main__ import person
from aurora_slice.ledger import check_folder

ADA = perm.Principal("ada", "Admin", desktops=frozenset({"plant"}))

def new(tmp_path):
    return core.Slice(core.load_story(), str(tmp_path))

def test_the_group_reaches_buzz_only_after_one_admin_yes_and_survives_a_restart(tmp_path):
    s = new(tmp_path)
    i = s.request_group(ADA)
    assert s.request_group(ADA) == i and s.buzz_mock.log == []
    for who in (person(s.story), perm.Principal("pete", "Admin", desktops=frozenset({"finance"}))):
        with pytest.raises(perm.Refused):
            s.approve(i, who)
    with pytest.raises(perm.Refused):
        s.request_group(person(s.story))
    s = new(tmp_path)                                           # held across a restart
    assert s.buzz_mock.log == [] and i in s.board.decide
    s.approve(i, ADA)
    assert [e["kind"] for e in s.buzz_mock.log] == [9007, 9000, 9000, 9000, 9000]
    with pytest.raises(perm.Refused):
        s.approve(i, ADA)
    assert s.request_group(ADA) is None and s.gate.pending == {} and s.gate._approved == {}
    assert check_folder(s.folder, state=True)[0] == []

def test_a_denied_group_is_not_made(tmp_path):
    s = new(tmp_path)
    s.deny(s.request_group(ADA), ADA)
    assert s.buzz_mock.log == [] and s.board.decide == {}

def test_a_relay_that_fails_part_way_is_asked_again_and_finishes_without_repeats(tmp_path):
    s = new(tmp_path)
    i = s.request_group(ADA)
    sign, sent = s.buzz_mock.as_signer, []
    def flaky(who):
        real = sign(who)
        def send(req):
            if len(sent) == 2:
                sent.append("down")
                raise ConnectionError("down")
            sent.append(req["kind"])
            return real(req)
        return send
    s.buzz_mock.as_signer = flaky
    with pytest.raises(ConnectionError):
        s.approve(i, ADA)
    (j,) = s.board.decide
    s.approve(j, ADA)
    assert j != i and [e["kind"] for e in s.buzz_mock.log] == [9007, 9000, 9000, 9000, 9000]

def test_a_budget_raise_waits_and_a_newer_request_replaces_it(tmp_path):
    s = new(tmp_path)
    assert s.set_budget("plant", 0, ADA) is None and s.caps["plant"] == 0
    i = s.set_budget("plant", 50, ADA)
    assert s.caps["plant"] == 0 and s.board.decide[i]["effect"] == "pay"
    with pytest.raises(perm.Refused):
        s.approve(i, person(s.story))
    assert s.set_budget("plant", 0, ADA) is None                # tightening drops the open raise
    with pytest.raises(perm.Refused):
        s.approve(i, ADA)
    j = s.set_budget("plant", 7, ADA)
    s = new(tmp_path)
    s.approve(j, ADA)
    assert s.caps["plant"] == 7 and check_folder(s.folder, state=True)[0] == []

def test_the_budget_sentence_takes_the_same_gate(tmp_path):
    s = new(tmp_path)
    s.say("set the budget to 0", ADA)
    s.say("raise the budget to 9", ADA)
    assert s.caps["plant"] == 0 and [d["kind"] for d in s.board.decide.values()] == ["budget"]

def test_an_admin_sentence_with_no_desktop_applies_to_all_of_theirs():
    both = perm.Principal("ada", "Admin", desktops=frozenset({"plant", "finance"}))
    apps = {"plant": 1, "finance": 2}
    assert workspace.targets(apps, both, "turn on air-gap") == ["finance", "plant"]
    for text in ("approve the send", "raise the budget to 9"):
        assert workspace.targets(apps, both, text) is None
    assert workspace.targets(apps, ADA, "turn on air-gap") is None
