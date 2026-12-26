import pytest
from helpers import *
from aurora_contracts.settings import Setting, SettingsService
from aurora_contracts.permissions import Denied

SCHEMA = [Setting("me.theme", "Scape", str, "signature", "me", "aurora"),
          Setting("ws.name", "Workspace name", str, "AURORA", "workspace", "aurora"),
          Setting("ws.passkey", "Passkeys required", bool, False, "workspace", "keycloak"),
          Setting("ws.key", "Model key", str, "", "workspace", "agentverse", secret=True),
          Setting("d.model", "Desktop model", str, "local", "desktop", "aurora", choices=("local", "cloud"))]

def svc(fail=False):
    wrote, led = [], []
    def w(k, t, v):
        if fail: raise IOError("part down")
        wrote.append((k, v))
    return SettingsService(SCHEMA, {"keycloak": w, "agentverse": w}, led.append), wrote, led

def test_types_roles_and_unknown_keys():
    s, *_ = svc()
    with pytest.raises(KeyError): s.set(OWNER, "nope", 1)
    with pytest.raises(ValueError): s.set(OWNER, "ws.passkey", "yes")
    with pytest.raises(ValueError): s.set(OWNER, "d.model", "moon", desktop="plant")
    with pytest.raises(Denied): s.set(MEMBER, "ws.name", "Acme")
    with pytest.raises(Denied): s.set(MEMBER, "d.model", "cloud", desktop="plant")
    with pytest.raises(ValueError): Setting("x", "x", str, "", "planet", "aurora")

def test_write_through_history_undo():
    s, wrote, led = svc()
    e = s.set(ADMIN, "ws.passkey", True)
    assert wrote == [("ws.passkey", True)] and led == [e]
    s.undo(ADMIN, e)
    assert s.get("ws.passkey", "*") is False and len(led) == 2

def test_failed_write_stores_nothing():
    s, _, led = svc(fail=True)
    with pytest.raises(IOError): s.set(ADMIN, "ws.passkey", True)
    assert s.get("ws.passkey", "*") is False and led == []

def test_locks_secrets_search():
    s, _, led = svc()
    s.set(MEMBER, "me.theme", "dune")
    with pytest.raises(Denied): s.lock(MEMBER, "me.theme")
    s.lock(ADMIN, "me.theme")
    with pytest.raises(Denied): s.set(MEMBER, "me.theme", "tide")
    e = s.set(ADMIN, "ws.key", "sk-123")
    assert "sk-123" not in repr(led) and s.get("ws.key", "*") == "********"
    with pytest.raises(Denied): s.undo(ADMIN, e)
    assert s.search("scape") == ["me.theme"]
