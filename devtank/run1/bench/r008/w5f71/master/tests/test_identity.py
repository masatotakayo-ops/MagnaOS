"""AgentVerse adapter over a socket against a mock cloudd: refusals never reach the server."""
import pytest
import mock_cloudd
from aurora_contracts import identity, permissions as perm
from aurora_contracts.adapters import AgentVerse

KEY, NOW = b"realm-key", 1000.0

def token(role="Owner", key=KEY, exp=2000):
    return identity.issue({"sub": "u", "role": role, "exp": exp, "desktops": ["plant"]}, key)

@pytest.fixture
def cloudd(tmp_path, g, ledger):
    server, transport = mock_cloudd.start()
    yield server, transport, AgentVerse(transport, g, ledger, lambda name: str(tmp_path))
    server.shutdown()
    server.server_close()

def call(adapter, tok, op, **args):
    return adapter.call(identity.authenticate(tok, KEY, NOW), op, "plant", args)

def test_the_mock_has_no_sign_in_of_its_own(cloudd):
    server, transport, _ = cloudd
    assert transport({"method": "GET", "path": "/api/projects", "body": None}) == {"route": True}
    assert server.seen == [("GET", "/api/projects")]

@pytest.mark.parametrize("tok", [None, "", token(key=b"other"), token("Owner")[:-1] + "x", token(exp=999), "a.b.c", "x.\u00e9"])
def test_no_caller_forged_or_expired_never_reaches_cloudd(cloudd, tok):
    server, _, av = cloudd
    with pytest.raises(perm.Refused):
        call(av, tok, "list_projects")
    with pytest.raises(perm.Refused):
        av.call(None, "list_projects", "plant")
    assert server.seen == []

def test_a_viewer_cannot_write_or_delete(cloudd):
    server, _, av = cloudd
    with pytest.raises(perm.Refused):
        call(av, token("Viewer"), "write_file", name="p", path="a.txt", content="x")
    with pytest.raises(perm.Refused):
        call(av, token("Viewer"), "delete_project", name="p")
    assert server.seen == []

def test_owner_read_reaches_a_pinned_route(cloudd):
    server, _, av = cloudd
    assert call(av, token(), "list_projects") == {"route": True}
    assert server.seen == [("GET", "/api/projects")]

def test_every_adapter_path_is_a_pinned_route(cloudd):
    server, transport, av = cloudd
    args = {"name": "p", "session": "s", "capability": "c", "path": "f", "content": "x", "request_id": "r", "behavior": "deny"}
    for op in av.ops:
        req = av.build(op, {k: args[k] for k in op.params})
        assert transport(req) == {"route": True}, op.name
