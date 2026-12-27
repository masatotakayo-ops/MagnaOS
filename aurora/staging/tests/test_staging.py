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
    second = perm.Principal("bo", "Admin", desktops=frozenset({"plant"}))
    with pytest.raises(perm.Refused):
        s.set_budget("plant", 0, me)
    for bad in (-1, float("nan"), "9", True):
        with pytest.raises(perm.Refused):
            s.set_budget("plant", bad, admin)
    lift = lambda amount: s.approve(s.set_budget("plant", amount, admin), second)
    held = s.set_budget("plant", 0, admin)
    assert s.caps == {} and s.board.decide[held]["effect"] == "access"      # held: nothing changed
    assert s.set_budget("plant", 0, admin) == held                           # asked twice, held once
    for who in (me, perm.Principal("vic", "Viewer", desktops=me.desktops)):
        with pytest.raises(perm.Refused):
            s.approve(held, who)
    assert s.caps == {}
    s.approve(held, second)
    assert s.caps == {"plant": 0.0}
    with pytest.raises(perm.Refused, match="nothing to decide"):
        s.approve(held, second)                                               # one yes, once
    s.say(s.story["request"], me)
    with pytest.raises(perm.Refused, match="nothing was run"):
        s.say("approve the start", me)
    assert s.board.decide["D2"]["body"].startswith("Stopped by budget: desktop budget")
    s = core.Slice(core.load_story(), str(tmp_path))          # the lowered budget survives
    with pytest.raises(perm.Refused, match="nothing was run"):
        s.say("approve the start", me)
    lift(5)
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
    assert claims["video"] == {"roomJoin": True, "room": "plant-x", "hidden": False} and claims["kind"] == "agent"
    with pytest.raises(perm.Refused):
        meeting.agent_token("k", "s" * 32, agent, "plant", "finance-x")
    with pytest.raises(perm.Refused):
        meeting.agent_token("k", "s" * 32, perm.Principal("lena", "Member", desktops=agent.desktops), "plant", "plant-x")

def test_the_group_is_set_up_only_after_one_admin_yes_and_survives_a_restart_while_held(tmp_path):
    from aurora_contracts.adapters.buzz import plan_group
    s = core.Slice(core.load_story(), str(tmp_path))
    me = person(s.story)
    admin = perm.Principal("ada", "Admin", desktops=frozenset({"plant"}))
    second = perm.Principal("bo", "Admin", desktops=frozenset({"plant"}))
    cid = "00000000-0000-0000-0000-000000000001"
    plan = plan_group([(admin, "ada"), (me, "lena"), (s.agent_for(me), "yield-analyst")], "plant",
                      name="Plant leads", channel=cid)
    held = s.set_up_group(admin, cid, plan)
    with pytest.raises(perm.Refused):
        s.approve(held, me)
    assert s.buzz_mock.log == []                                    # nothing reached Buzz
    s = core.Slice(core.load_story(), str(tmp_path))                # killed while held
    assert s.set_up_group(admin, cid, plan) == held
    s.approve(held, second)
    assert [e["kind"] for e in s.buzz_mock.log] == [9007, 9000, 9000, 9000]
    assert s.set_up_group(admin, cid, plan) is None and check_folder(s.folder, state=True)[0] == []

def test_eighty_percent_of_a_desktop_budget_warns_in_the_ledger_and_in_decide(tmp_path):
    s = core.Slice(core.load_story(), str(tmp_path))
    me = person(s.story)
    admin = perm.Principal("ada", "Admin", desktops=frozenset({"plant"}))
    second = perm.Principal("bo", "Admin", desktops=frozenset({"plant"}))
    s.approve(s.set_budget("plant", 1.25, admin), second)            # one job of cost 1 is 80 percent
    s.say(s.story["request"], me)
    s.say("approve the start", me)
    warns = [e for e in s.ledger.events if e["type"] == "budget.warn"]
    assert [round(e["data"]["used"], 2) for e in warns] == [0.8]
    assert [d["warning"] for d in s.board.decide.values()] == ["Budget warning: 80 percent used"]
