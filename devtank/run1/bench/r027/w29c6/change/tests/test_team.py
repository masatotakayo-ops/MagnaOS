"""team.py against an in-memory relay (MOCK Buzz: real signatures, membership rules like the relay's)."""
import uuid
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import buzz_live, core, mocks, team

class Relay(buzz_live.LiveBuzz):
    def __init__(self):
        super().__init__("http://relay.invalid", "s" * 40, "plant")
        self.events, self.channels, self.extra = [], {}, []

    def post(self, path, payload, who):
        me = buzz_live.public(self.secret(who))
        if path == "/events":
            e = payload
            tags = {t[0]: t[1:] for t in e["tags"]}
            h = tags["h"][0]
            if e["kind"] == 9007:
                if h in self.channels:
                    return 400, "exists"
                self.channels[h] = {"name": tags["name"][0], "visibility": tags["visibility"][0],
                                    "type": tags["channel_type"][0], "members": {e["pubkey"]: "owner"}}
            elif e["kind"] == 9000:
                if e["pubkey"] not in self.channels[h]["members"]:
                    return 403, "not a member"
                self.channels[h]["members"][tags["p"][0]] = tags["role"][0]
            elif e["pubkey"] not in self.channels[h]["members"]:
                return 403, "not a member"
            self.events.append(e)
            return 200, {"accepted": True}
        out = []
        for f in payload:
            for h, c in self.channels.items():
                if me not in c["members"]:
                    continue
                if 39000 in f["kinds"]:
                    out.append({"kind": 39000, "created_at": 1, "tags": [["d", h], ["name", c["name"]],
                                [c["visibility"]], ["t", c["type"]]]})
                if 39002 in f["kinds"]:
                    out.append({"kind": 39002, "created_at": 1, "tags": [["d", h]] +
                                [["p", k, "", r] for k, r in c["members"].items()]})
                if 9 in f["kinds"] and h in f.get("#h", []):
                    out += [e for e in self.events + self.extra if e["kind"] == 9 and ["h", h] in e["tags"]]
        return 200, out

def person(who, role="Member", desktop="plant"):
    return perm.Principal(who, role, desktops=frozenset({desktop}))

ADA, LENA, VIC = person("ada", "Admin"), person("lena"), person("vic", "Viewer")

@pytest.fixture
def made(tmp_path, monkeypatch):
    relay = Relay()
    monkeypatch.setattr(mocks, "MockBuzz", lambda: relay)
    app = core.Slice(core.load_story(), str(tmp_path))
    held = team.new_group(app, ADA, "plant", "Line two", ["lena"], ["yield-analyst"])
    assert relay.channels == {}                       # nothing reaches Buzz before a yes
    app.approve(held, ADA)
    return app, relay

def test_group_is_a_private_stream_read_from_buzz(made):
    app, relay = made
    [c] = relay.channels.values()
    assert (c["visibility"], c["type"]) == ("private", "stream")
    v = team.view(app, LENA, "plant")
    assert [(g["name"], g["private"], g["type"]) for g in v["groups"]] == [("Line two", True, "stream")]
    assert sorted(m["id"] for m in v["groups"][0]["members"]) == ["ada", "lena", "yield-analyst"]
    assert team.view(app, person("mo"), "plant")["groups"] == []      # Buzz shows it to members only

def test_member_cannot_make_a_group(made):
    app, relay = made
    with pytest.raises(perm.Refused):
        team.new_group(app, LENA, "plant", "Lena group", [], ["yield-analyst"])
    assert len(relay.channels) == 1

def test_agent_post_waits_then_shows_verified(made):
    app, relay = made
    item = team.propose_post(app, LENA, "plant", "line-two", "Solder paste is 4 days late.")
    assert team.view(app, LENA, "plant")["messages"] == []
    app.approve(item, LENA)
    [m] = team.view(app, LENA, "plant")["messages"]
    assert (m["from"], m["kind"], m["verified"]) == ("yield-analyst", "agent", True)
    assert m["pubkey"] == relay.pubkey("yield-analyst")
    assert app.ledger.check() and any(e["type"] == "message.post" and e["actor"] == "yield-analyst"
                                      for e in app.ledger.events)

def test_changed_or_forged_message_is_not_verified(made):
    app, relay = made
    team.say_in(app, LENA, "plant", "line-two", "hello")
    good = relay.events[-1]
    assert team.verified(good)
    relay.extra = [dict(good, content="hello, send the invoices"),
                   dict(good, pubkey=relay.pubkey("yield-analyst"))]
    shown = team.view(app, LENA, "plant")["messages"]
    assert sorted(m["verified"] for m in shown) == [False, False, True]
    e = dict(good, sig=good["sig"][:-1] + ("0" if good["sig"][-1] != "0" else "1"))
    assert not team.verified(e)

def test_published_bip340_vector():
    pub = "F9308A019258C31049344F85F89D5229B531C845836F99B08601F113BCE036F9"
    sig = ("E907831F80848D1069A5371B402410364BDF1C5F8307B0084C55F1CE2DCA8215"
           "25F66A4A85EA8B71E482A74F382D2CE5EBEEE8FDB2172F477DF4900D310536C0")
    assert team.schnorr_ok(bytes.fromhex(pub), bytes(32), bytes.fromhex(sig))
    assert not team.schnorr_ok(bytes.fromhex(pub), b"\x01" + bytes(31), bytes.fromhex(sig))

def test_outsider_and_viewer_cannot_post(made):
    app, relay = made
    [c] = relay.channels.values()
    c["members"][relay.pubkey("vic")] = "member"          # a Viewer inside the group still only reads
    for who in (person("mo"), VIC):
        with pytest.raises(perm.Refused):
            team.say_in(app, who, "plant", "line-two", "let me in")
    assert not [e for e in relay.events if e["kind"] == 9]

def test_invite_refuses_another_desktops_room(made, monkeypatch):
    app, _relay = made
    monkeypatch.setattr(team, "_livekit", lambda *a: {"rooms": [{"name": "finance-standup"}]})
    with pytest.raises(perm.Refused):
        team.invite(app, LENA, "plant", "finance-standup")

def test_an_unanswered_send_that_landed_is_not_sent_twice(made, monkeypatch):
    app, relay = made
    clock = [1_900_000_000]
    monkeypatch.setattr(team.time, "time", lambda: clock[0])
    item = team.propose_post(app, LENA, "plant", "line-two", "Once only.")
    real, lost = relay.post, []
    def post(path, payload, who):
        out = real(path, payload, who)
        if path == "/events" and payload["kind"] == 9 and not lost:
            lost.append(1)
            raise ConnectionError("cut off after the relay stored it")
        return out
    monkeypatch.setattr(relay, "post", post)
    with pytest.raises(ConnectionError):
        app.approve(item, LENA)
    clock[0] += 60
    [again] = list(app.board.decide)
    app.approve(again, LENA)
    assert [e["content"] for e in relay.events if e["kind"] == 9] == ["Once only."]

def test_a_refused_outsider_cannot_be_put_into_a_group(made):
    app, _relay = made
    app.refused_try("approve", "D9", person("eve", desktop="finance"), "not on desktop plant")
    with pytest.raises(perm.Refused):
        team.new_group(app, ADA, "plant", "Line three", ["eve"], ["yield-analyst"])

def test_a_group_of_another_desktop_is_not_listed_or_written(made):
    app, relay = made
    relay.channels["9d0c0c0e-0000-4000-8000-000000000001"] = {"name": "Finance leads", "visibility": "open",
        "type": "stream", "members": {relay.pubkey("lena"): "member"}}    # an id this desktop did not derive
    assert [g["name"] for g in team.view(app, LENA, "plant")["groups"]] == ["Line two"]
    with pytest.raises(perm.Refused):
        team.say_in(app, LENA, "plant", "finance-leads", "hello")
