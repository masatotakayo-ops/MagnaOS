"""Group set-up and budget changes pass the safety gate: held, approved once, recorded in the Ledger."""
import pytest
from aurora_contracts import gate as gates, permissions as perm
from aurora_slice import core
from aurora_slice.__main__ import person
from aurora_slice.ledger import check_folder

ADMIN = perm.Principal("ada", "Admin", desktops=frozenset({"plant"}))
GROUP = {"channel": "plant-leads", "name": "Plant leads", "type": "stream", "visibility": "private",
         "members": [["aurora-service", "service"], ["lena", "person"], ["yield-analyst", "agent"]]}

class Relay:
    """Only what set-up needs: it keeps every request, and may be down."""
    def __init__(self):
        self.got, self.down = [], False
    def channel(self, name):
        return "id-" + name
    def pubkey(self, who):
        return "key-" + who
    def as_signer(self, who):
        def send(req):
            if self.down:
                raise ConnectionError("relay down")
            self.got.append((req.get("signer", who), req["kind"]))
        return send

def make(tmp_path):
    s = core.Slice(core.load_story(), str(tmp_path))
    s.buzz_mock.channel, s.buzz_mock.pubkey = Relay().channel, Relay().pubkey
    relay = Relay()
    s.buzz_mock.as_signer = relay.as_signer
    return s, relay

def recorded(s, etype, **data):
    return [e for e in s.ledger.events if e["type"] == etype and all(e["data"].get(k) == v for k, v in data.items())]

def test_group_set_up_sends_nothing_until_an_admin_approves_and_only_once(tmp_path):
    s, relay = make(tmp_path)
    item = s.setup_group(GROUP, ADMIN)
    assert s.setup_group(GROUP, ADMIN) == item and list(s.board.decide) == [item]
    assert relay.got == [] and recorded(s, "decision.needed", id=item)
    assert not recorded(s, "admin.action", act="setup_group")
    with pytest.raises(perm.Refused, match="may not approve"):
        s.approve(item, person(s.story))
    assert relay.got == []
    s.approve(item, ADMIN)
    assert [k for _w, k in relay.got] == [9007, 9000, 9000, 9000] and relay.got[-1][0] == "aurora-service"
    assert recorded(s, "decision.done", id=item, outcome="approved")
    assert recorded(s, "admin.action", cat="aurora", act="setup_group")
    with pytest.raises(perm.Refused, match="nothing to decide"):
        s.approve(item, ADMIN)
    assert s.setup_group(GROUP, ADMIN) is None and len(relay.got) == 4
    assert check_folder(s.folder, state=True)[0] == []

def test_a_budget_changes_only_after_approval_and_a_no_leaves_it(tmp_path):
    s, _ = make(tmp_path)
    item = s.set_budget("plant", 7, ADMIN)
    assert s.caps == {} and not recorded(s, "admin.action", act="set")
    s.deny(item, ADMIN)
    assert s.caps == {}
    item = s.set_budget("plant", 7, ADMIN)
    s.approve(item, ADMIN)
    assert s.caps == {"plant": 7.0} and len(recorded(s, "admin.action", cat="budget", act="set")) == 1

def test_a_token_for_one_amount_does_not_set_another_or_work_twice(tmp_path):
    s, _ = make(tmp_path)
    item = s.set_budget("plant", 7, ADMIN)
    token = s.gate.approve(item, ADMIN)
    with pytest.raises(perm.Refused, match="approval does not match"):
        s._admin(ADMIN).call(ADMIN, "set_budget", "plant", {"desktop": "plant", "amount": 999.0}, approval=token)
    item = s.set_budget("plant", 8, ADMIN)
    token = s.gate.approve(item, ADMIN)
    args = {"desktop": "plant", "amount": 8.0}
    s._admin(ADMIN).call(ADMIN, "set_budget", "plant", args, approval=token)
    with pytest.raises(perm.Refused, match="already used"):
        s._admin(ADMIN).call(ADMIN, "set_budget", "plant", args, approval=token)

def test_a_held_budget_survives_a_restart_and_is_then_approved_once(tmp_path):
    s = core.Slice(core.load_story(), str(tmp_path))
    item = s.set_budget("plant", 7, ADMIN)
    s = core.Slice(core.load_story(), str(tmp_path))
    assert s.caps == {} and item in s.board.decide
    s.approve(item, ADMIN)
    assert core.Slice(core.load_story(), str(tmp_path)).caps == {"plant": 7.0}

def test_a_relay_failure_spends_the_yes_and_asks_again(tmp_path):
    s, relay = make(tmp_path)
    item = s.setup_group(GROUP, ADMIN)
    relay.down = True
    with pytest.raises(ConnectionError):
        s.approve(item, ADMIN)
    again = next(iter(s.board.decide))
    assert again != item and s.gate._approved == {} and recorded(s, "admin.action", act="setup_group failed")
    relay.down = False
    s.approve(again, ADMIN)
    assert len(relay.got) == 4
