# On the base master E0117: does an admin's lock, and an unlock, survive a restart of the workspace?
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "r022", "we0c1", "master"))
from aurora_contracts import permissions as perm
from aurora_slice import workspace
ADA = perm.Principal("ada", "Admin", desktops=frozenset({"plant"}))
LENA = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))
d = tempfile.mkdtemp(); top = workspace.Workspace(d)
top.settings.lock("sys.airgap", ADA, True); top.settings.unlock("priv.retention", ADA)
again = workspace.Workspace(d).settings
print("lock on sys.airgap after restart:", again.locks.get("sys.airgap"))
print("unlocked priv.retention locked again:", "priv.retention" in again.locks)
