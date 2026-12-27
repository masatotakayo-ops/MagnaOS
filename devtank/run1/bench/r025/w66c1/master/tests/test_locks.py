"""Admin locks and unlocks survive a workspace restart (from E0127; the door it tested was replaced by E0129's)."""
from aurora_contracts import permissions as perm
from aurora_slice import workspace

ADA = perm.Principal("ada", "Admin", desktops=frozenset({"plant"}))
LENA = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))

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
