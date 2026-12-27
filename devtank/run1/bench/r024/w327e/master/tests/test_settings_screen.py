"""The Settings door, without Docker: one record per change, kept across a restart, unlock too."""
import pytest
from aurora_contracts import permissions as perm
from aurora_slice import settings_api, workspace

ADA = perm.Principal("ada", "Admin", desktops=frozenset({"plant"}))
LENA = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))

def changed(top, key):
    return [e for e in top.ledger.events if e["type"] == "setting.changed" and e["data"]["key"] == key]

@pytest.fixture(autouse=True)
def names(monkeypatch):
    monkeypatch.setattr(settings_api, "models", lambda: ["stand-in", "stand-in-b"])
    monkeypatch.delenv("AURORA_MODEL", raising=False)

def test_one_change_one_record_and_kept(tmp_path):
    top = workspace.Workspace(str(tmp_path))
    assert settings_api.change(top, ADA, "sys.airgap", True)["changed"]
    assert not settings_api.change(top, ADA, "sys.airgap", True)["changed"]
    assert len(changed(top, "sys.airgap")) == 1
    assert workspace.Workspace(str(tmp_path)).settings.get("sys.airgap", LENA) is True

def test_refusals_write_nothing(tmp_path):
    top = workspace.Workspace(str(tmp_path))
    n = len(top.ledger.events)
    for who, key, value in ((LENA, "sys.airgap", True), (ADA, "sys.airgap", "yes"), (ADA, "aur.gate", False),
                            (ADA, "aur.answer_model", "other"), (ADA, "me.quietFrom", 1)):
        with pytest.raises(perm.Refused):
            settings_api.change(top, who, key, value)
    assert len(top.ledger.events) == n

def test_the_server_model_is_not_a_change(tmp_path):
    top = workspace.Workspace(str(tmp_path))
    assert not settings_api.change(top, ADA, "aur.answer_model", "stand-in")["changed"]
    assert settings_api.change(top, ADA, "aur.answer_model", "stand-in-b")["changed"]

def test_an_unlock_survives_a_restart(tmp_path):
    top = workspace.Workspace(str(tmp_path))
    assert "priv.retention" in top.settings.locks       # a company starts with the schema's locks
    top.settings.unlock("priv.retention", ADA)
    assert "priv.retention" not in workspace.Workspace(str(tmp_path)).settings.locks

def test_a_lock_an_admin_set_survives_a_restart(tmp_path):
    top = workspace.Workspace(str(tmp_path))
    top.settings.lock("sys.airgap", ADA, True)
    assert workspace.Workspace(str(tmp_path)).settings.get("sys.airgap", LENA) is True
    again = workspace.Workspace(str(tmp_path)).settings
    assert again.locks["sys.airgap"] == {"value": True, "by": "ada"} and all(isinstance(k, str) for k in again.locks)
