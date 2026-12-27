"""The Admin door: old tokens die at a role change, the screen offers what the door takes, budgets act."""
import base64, json
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import admin, answer, core, desktops, workspace
from aurora_slice.ledger import check_folder

def person(uid, role, *d):
    return perm.Principal(uid, role, desktops=frozenset(d))

OMAR, ADA, BO = person("omar", "Owner", "plant", "finance"), person("ada", "Admin", "plant"), person("bo", "Admin", "plant")
LENA = person("lena", "Member", "plant")

class KC:
    def __init__(self):
        self.role = {"omar": "Owner", "ada": "Admin", "bo": "Admin", "lena": "Member"}
    def groups(self):
        return ["plant", "finance"]
    def users(self):
        return [{"id": u, "username": u, "name": u.title(), "role": r, "desktops": ["plant"]} for u, r in self.role.items()]
    def set_role(self, uid, role):
        self.role[uid] = role

def token(iat):
    return "h.%s.s" % base64.urlsafe_b64encode(json.dumps({"iat": iat}).encode()).decode().rstrip("=")

def stack(data, kc, now=1000.0):
    top = workspace.Workspace(str(data))
    boards = desktops.Desktops(str(data), lambda d, s, f: core.Slice(s, f, holder=top.settings))
    return admin.Admin(top, kc, boards, clock=lambda: now)

def demote(o, asker=OMAR, approver=OMAR, uid="ada", role="Viewer"):
    return o.decide(approver, o.ask(asker, uid, role), "approve")

def test_old_token_is_refused_and_new_one_taken(tmp_path):
    kc = KC()
    o = stack(tmp_path, kc)
    assert o.door(ADA, token(990)) is ADA
    demote(o)
    assert kc.role["ada"] == "Viewer"
    for iat in (990, 1000, 1000 + admin.SKEW):                 # issued before the change, or too close to tell
        with pytest.raises(perm.Refused):
            o.door(ADA, token(iat))
    o.door(person("ada", "Viewer", "plant"), token(990))       # the token agrees: nothing to refuse
    o.door(ADA, token(1001 + admin.SKEW))                      # Keycloak issued it later: Keycloak is believed
    o.door(LENA, token(990))
    with pytest.raises(perm.Refused):
        o.door(ADA, "h.e30.s")                                 # no iat on a mismatch: refused

def test_the_change_survives_a_restart(tmp_path):
    kc = KC()
    demote(stack(tmp_path, kc))
    o = stack(tmp_path, kc)
    with pytest.raises(perm.Refused):
        o.door(ADA, token(990))
    bad, entries = check_folder(str(tmp_path / "_workspace"))
    assert not bad
    assert [e["data"]["act"] for e in entries if e["type"] == "admin.action"] == ["asked", "set"]

def test_nothing_changes_before_a_yes_and_a_no_drops_it(tmp_path):
    kc = KC()
    o = stack(tmp_path, kc)
    i = o.ask(OMAR, "lena", "Admin")
    assert o.ask(OMAR, "lena", "Admin") == i and kc.role["lena"] == "Member"
    o.decide(OMAR, i, "deny")
    with pytest.raises(perm.Refused):
        o.decide(OMAR, i, "approve")
    assert kc.role["lena"] == "Member"

@pytest.mark.parametrize("who", [LENA, person("v", "Viewer", "plant"),
                                 perm.Principal("lena", "Member", desktops=frozenset({"plant"}),
                                                admin_of=frozenset({"plant", "p_x"}))])
def test_only_an_admin_role_changes_roles(tmp_path, who):
    o = stack(tmp_path, KC())
    for call in (lambda: o.view(who), lambda: o.ask(who, "ada", "Viewer")):
        with pytest.raises(perm.Refused):
            call()
    i = o.ask(OMAR, "ada", "Viewer")
    with pytest.raises(perm.Refused):
        o.decide(who, i, "approve")

def test_screen_offers_exactly_what_the_door_takes(tmp_path):
    o = stack(tmp_path, KC())
    for actor in (OMAR, ADA):
        shown = {u["id"]: u["offer"] for u in o.view(actor)["users"]}
        for uid in shown:
            for role in ("Owner", "Admin", "Member", "Viewer", "Guest"):
                try:
                    o.decide(actor, o.ask(actor, uid, role), "deny")
                    took = True
                except perm.Refused:
                    took = False
                assert took == (role in shown[uid]), (actor.id, uid, role)

def test_a_demoted_asker_loses_the_request(tmp_path):
    kc = KC()
    o = stack(tmp_path, kc)
    i = o.ask(BO, "lena", "Admin")
    demote(o, uid="bo")
    with pytest.raises(perm.Refused):
        o.decide(ADA, i, "approve")
    assert kc.role["lena"] == "Member"

def test_second_person_setting_is_obeyed(tmp_path, monkeypatch):
    monkeypatch.setenv("AURORA_SECOND_PERSON", "on")
    kc = KC()
    o = stack(tmp_path, kc)
    i = o.ask(ADA, "lena", "Admin")
    assert [w["may_decide"] for w in o.view(ADA)["waiting"]] == [False]
    with pytest.raises(perm.Refused):
        o.decide(ADA, i, "approve")
    o.decide(BO, i, "approve")
    assert kc.role["lena"] == "Admin"

class Model:
    name = "stand-in"
    def reply(self, *a):
        return {"response": "ok", "done": True, "model": "stand-in"}

def test_a_lowered_budget_stops_the_next_job_and_shows(tmp_path):
    o = stack(tmp_path, KC())
    app, lock = o.boards.get("plant")
    ask = lambda: answer.ask(app, lock, lambda: None, "why is the sky blue", LENA, "plant", Model())
    ask()
    item = app.set_budget("plant", 0, ADA)
    row = lambda: [d for d in o.view(ADA)["desktops"] if d["key"] == "plant"][0]
    assert row()["waiting"] == [{"id": item, "amount": 0.0, "may_decide": True}]
    ask()                                        # held, not yet applied
    app.approve(item, ADA)
    assert row()["limit"] == 0 and row()["spent"] == 2 and not row()["waiting"]
    with pytest.raises(perm.Refused, match="desktop budget"):
        ask()
    assert [d for d in o.view(ADA)["desktops"] if d["key"] == "finance"][0] == {"key": "finance", "on": False}

def test_keycloak_failing_half_way_still_fails_closed_after_a_restart(tmp_path):
    kc = KC()
    def broken(uid, role):
        raise OSError("Keycloak is away")
    kc.set_role = broken
    with pytest.raises(OSError):
        demote(stack(tmp_path, kc))
    with pytest.raises(perm.Refused):
        stack(tmp_path, kc).door(ADA, token(990))

def test_the_owner_is_never_offered_a_change(tmp_path):
    o = stack(tmp_path, KC())
    assert {u["id"]: u["offer"] for u in o.view(ADA)["users"]}["omar"] == []
    with pytest.raises(perm.Refused):
        o.ask(ADA, "omar", "Viewer")

# a wizard-made workspace: tokens carry the Keycloak subject, AURORA calls people by name
NAMES = {n: {"sub": "kc-" + n, "role": r, "desktops": ["plant"]}
         for n, r in (("omar", "Owner"), ("ada", "Admin"), ("lena", "Member"))}

class SubKC(KC):
    def __init__(self):
        self.role = {"kc-" + n: r["role"] for n, r in NAMES.items()}

def wizard(tmp_path, kc):
    top = workspace.Workspace(str(tmp_path))
    boards = desktops.Desktops(str(tmp_path), lambda d, s, f: core.Slice(s, f, holder=top.settings))
    return admin.Admin(top, kc, boards, clock=lambda: 1000.0, people=lambda: NAMES)

def test_wizard_people_keep_their_names_and_the_door_reads_the_subject(tmp_path):
    kc = SubKC()
    o = wizard(tmp_path, kc)
    shown = {u["id"]: u["offer"] for u in o.view(ADA)["users"]}
    assert sorted(shown) == ["ada", "lena", "omar"] and shown["ada"] == []      # own row, by name
    assert demote(o, uid="ada")["role"] == "Viewer"
    assert kc.role["kc-ada"] == "Viewer"
    with pytest.raises(perm.Refused):
        o.door(person("kc-ada", "Admin", "plant"), token(990))

def test_the_roster_follows_the_role(tmp_path):
    o = wizard(tmp_path, SubKC())
    demote(o, uid="lena")
    seen = o.roster(NAMES)
    assert seen["lena"]["role"] == "Viewer" and NAMES["lena"]["role"] == "Member"

    class App:
        roster = staticmethod(lambda: seen)
    assert desktops.on_desktop(App, "plant") == ["ada", "omar"]                 # no longer in the group set-up
