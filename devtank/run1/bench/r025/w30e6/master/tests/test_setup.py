"""First-run setup against a stand-in for the Keycloak port (the real one is checked live)."""
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import first_run, workspace
from aurora_slice import model, settings_api

CODE = "c" * 64

class Kc:
    def __init__(self, users=(), fail=None):
        self.users, self.groups, self.fail = {u: {} for u in users}, set(), fail
    def has_users(self): return bool(self.users)
    def add_group(self, n): self.groups.add(n)
    def add_user(self, p):
        if p["username"] == self.fail:
            raise OSError("Keycloak went away")
        uid = "id-" + p["username"]
        self.users[uid] = p
        return uid
    def delete_user(self, uid): del self.users[uid]

def ask(**change):
    a = {"code": CODE, "workspace": "Acme Robotics", "desktops": ["Plant", "Finance", "Personal"], "model": "m1",
         "owner": {"name": "Omar Haddad", "email": "omar@acme.test", "username": "omar", "password": "x" * 12},
         "people": [{"name": "Lena F", "email": "lena@acme.test", "username": "lena", "password": "y" * 12,
                     "role": "Member", "desktops": ["Plant"]}]}
    a.update(change)
    return a

def make(tmp_path, kc=None, code=CODE):
    kc = kc or Kc()
    return first_run.FirstRun(workspace.Workspace(str(tmp_path)), kc, code, lambda: ["m1", "m2"]), kc

def refused(run, a, words):
    with pytest.raises(perm.Refused) as e:
        run.run(a)
    assert str(e.value).startswith("setup refused: ") and words in str(e.value), str(e.value)

def test_creates_people_groups_and_record_once(tmp_path):
    run, kc = make(tmp_path)
    assert run.run(ask())["desktops"] == ["finance", "plant"]
    assert kc.groups == {"plant", "finance"}
    assert kc.users["id-omar"]["role"] == "Owner" and kc.users["id-omar"]["desktops"] == ["finance", "plant"]
    assert kc.users["id-lena"]["desktops"] == ["plant"] and kc.users["id-lena"]["role"] == "Member"
    done = [e for e in run.top.ledger.events if e["type"] == "admin.action" and e["data"].get("act") == "finished"]
    assert len(done) == 1 and done[0]["actor"] == "id-omar"
    refused(run, ask(), "already set up")

def test_record_survives_restart(tmp_path):
    run, kc = make(tmp_path)
    run.run(ask(airgap=True))
    again, _ = make(tmp_path, Kc())          # even with an emptied realm it stays closed
    assert again.done and again.record["model"] == "m1" and again.record["workspace"] == "Acme Robotics"
    assert again.top.settings.values[("sys.airgap", "workspace")] is True
    assert run.top.ledger.check() and again.closed() == "this workspace is already set up"
    refused(again, ask(), "already set up")

@pytest.mark.parametrize("code", ["", "wrong", None, "c" * 63])
def test_wrong_code(tmp_path, code):
    run, kc = make(tmp_path)
    refused(run, ask(code=code), "setup code is wrong")
    assert not kc.users and not kc.groups

def test_no_code_configured_is_closed(tmp_path):
    run, kc = make(tmp_path, code="")
    refused(run, ask(code=""), "setup code is wrong")
    assert run.closed() == "no setup code is configured on this server"

def test_realm_with_people_is_not_empty(tmp_path):
    run, kc = make(tmp_path, Kc(users=["someone"]))
    refused(run, ask(), "already has people")
    assert set(kc.users) == {"someone"}

def bad_person(**change):
    return ask(people=[dict(ask()["people"][0], **change)])

@pytest.mark.parametrize("a,words", [
    (ask(workspace="<b>"), "workspace name"),
    (ask(desktops=["Plant", "Personal"]), "at least two"),
    (ask(desktops=["Plant", "plant"]), "both called"),
    (ask(desktops=["Plant", "p_abc"]), "not starting with p_"),
    (ask(model="gpt-9"), "one the model service offers"),
    (bad_person(role="Owner"), "one Owner"),
    (bad_person(password="short"), "at least 12"),
    (bad_person(username="omar"), "listed twice"),
    (bad_person(username="service-account-x"), "user name"),
    (bad_person(desktops=["Lab"]), "does not exist"),
])
def test_refused_before_anything_is_created(tmp_path, a, words):
    run, kc = make(tmp_path)
    refused(run, a, words)
    assert not kc.users and not kc.groups and not run.done

def test_failure_half_way_removes_the_people_and_allows_a_retry(tmp_path):
    run, kc = make(tmp_path, Kc(fail="lena"))
    with pytest.raises(OSError):
        run.run(ask())
    assert not kc.users and not run.done
    kc.fail = None
    assert run.run(ask())["people"] == 2

def test_home_page_lists_only_my_desktops(tmp_path):
    run, _ = make(tmp_path)
    page = b"x const SPACES=[{n:'Plant',g:['a'],st:[4,3]},{n:'Finance',st:[2,1]}]; y</body>"
    assert first_run.home(page, run, ["plant", "personal"]) == page          # not set up: unchanged
    run.run(ask(workspace="Acme Robotics"))
    out = first_run.home(page, run, ["plant", "personal"])
    assert b'"n": "Plant"' in out and b'"n": "Personal"' in out and b"Finance" not in out
    assert b'COMPANY.set("Acme Robotics"' in out and b".wk-new{display:none" in out
    with pytest.raises(RuntimeError):
        first_run.home(b"<body></body>", run, ["plant"])

def test_the_model_chosen_at_setup_is_the_settings_value_and_is_asked(tmp_path, monkeypatch):
    run, _ = make(tmp_path)
    run.run(ask(model="m2"))
    assert settings_api.stored(run.top.settings, settings_api.MODEL) == "m2"
    monkeypatch.setattr(model, "chosen", lambda: settings_api.stored(run.top.settings, settings_api.MODEL))
    assert model.Model().name == "m2"
    again = workspace.Workspace(str(tmp_path))                      # a restart
    assert settings_api.stored(again.settings, settings_api.MODEL) == "m2"
