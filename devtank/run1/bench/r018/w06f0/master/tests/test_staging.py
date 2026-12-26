"""The G4 staging pieces that can be checked without the stack."""
import base64, io, json
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import buzz_live, core, meeting, model
from aurora_slice.__main__ import person
from aurora_slice.ledger import check_folder

def test_schnorr_matches_the_bip340_vector_zero():
    key = (3).to_bytes(32, "big")
    assert buzz_live.public(key) == "f9308a019258c31049344f85f89d5229b531c845836f99b08601f113bce036f9"
    assert buzz_live.sign(key, bytes(32), bytes(32)) == (
        "e907831f80848d1069a5371b402410364bdf1c5f8307b0084c55f1ce2dca8215"
        "25f66a4a85ea8b71e482a74f382d2ce5ebeee8fdb2172f477df4900d310536c0")

def test_after_a_restart_the_agents_own_message_reads_back_under_its_name():
    buzz = buzz_live.LiveBuzz("http://relay", "s" * 32, "plant")
    sent = buzz_live.public(buzz.secret("yield-analyst"))
    reply = [{"id": "e1", "pubkey": sent, "created_at": 1, "tags": [["h", buzz.channel("g")]], "content": "x"}]
    buzz.post = lambda path, payload, who: (200, reply)      # a new process: nothing named yet
    got = buzz.as_signer("yield-analyst")({"query": [{"#h": ["g"]}]})
    assert [(e["pubkey"], e["tags"]) for e in got] == [("yield-analyst", [["h", "g"]])]

def test_two_desktops_get_two_identities_and_two_channels():
    a, b = (buzz_live.LiveBuzz("http://relay", "s" * 32, d) for d in ("plant", "finance"))
    assert a.pubkey("yield-analyst") != b.pubkey("yield-analyst") and a.channel("g") != b.channel("g")

def test_a_budget_stop_shows_in_decide_and_only_an_admin_can_lift_it_across_a_restart(tmp_path):
    s = core.Slice(core.load_story(), str(tmp_path))
    me = person(s.story)
    admin = perm.Principal("ada", "Admin", desktops=frozenset({"plant"}))
    with pytest.raises(perm.Refused):
        s.set_budget("plant", 0, me)
    for bad in (-1, float("nan"), "9", True):
        with pytest.raises(perm.Refused):
            s.set_budget("plant", bad, admin)
    s.set_budget("plant", 0, admin)
    s.say(s.story["request"], me)
    with pytest.raises(perm.Refused, match="nothing was run"):
        s.say("approve the start", me)
    assert s.board.decide["D1"]["body"].startswith("Stopped by budget: desktop budget")
    s = core.Slice(core.load_story(), str(tmp_path))          # the lowered budget survives
    with pytest.raises(perm.Refused, match="nothing was run"):
        s.say("approve the start", me)
    s.say("approve " + s.set_budget("plant", 5, admin), admin)      # a raise is held like any payment
    s.say("approve the start", me)
    s.say("approve the send", me)
    assert s.jobs["J1"].state == "done" and check_folder(s.folder, state=True)[0] == []

def test_a_cloud_model_gets_no_classified_data_and_nothing_while_air_gapped():
    p = perm.Principal("lena", "Member", desktops=frozenset({"plant"}), clearance="confidential")
    with pytest.raises(perm.Refused, match="classified"):
        model.Model("http://x", cloud=True).generate(p, "plant", "hi", "confidential")
    with pytest.raises(perm.Refused, match="air-gapped"):
        model.Model("http://x", cloud=True, airgapped=lambda: True).generate(p, "plant", "hi")
    with pytest.raises(perm.Refused, match="not on desktop"):
        model.Model("http://x").generate(p, "finance", "hi")

def test_a_meeting_token_is_for_an_agent_and_its_own_desktop():
    agent = perm.Principal("a", "Member", kind="agent", owner="lena", desktops=frozenset({"plant"}))
    tok = meeting.agent_token("k", "s" * 32, agent, "plant", "plant-x")
    claims = json.loads(base64.urlsafe_b64decode(tok.split(".")[1] + "=="))
    assert claims["video"] == {"roomJoin": True, "room": "plant-x", "hidden": False,
                               "canPublish": False, "canPublishData": False} and claims["kind"] == "agent"
    with pytest.raises(perm.Refused):
        meeting.agent_token("k", "s" * 32, agent, "plant", "finance-x")
    with pytest.raises(perm.Refused):
        meeting.agent_token("k", "s" * 32, perm.Principal("lena", "Member", desktops=agent.desktops), "plant", "plant-x")
