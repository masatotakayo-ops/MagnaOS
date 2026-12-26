"""What AgentVerse does with an argument, not what it looks like to AURORA (E0042)."""
import os
import pytest
import mock_cloudd
from aurora_contracts import permissions as perm
from aurora_contracts.adapters.agentverse import AgentVerse
from aurora_contracts.gate import Gate

def adapter(transport, ledger, root):
    return AgentVerse(transport, Gate(), ledger, lambda n: str(root))

@pytest.mark.parametrize("path", [
    " /etc/cron.d/x", "~/.claude/settings.json", "~", "a.txt ",           # agentd trims and expands these
    ".claude/settings.json", "./.codex/config.toml", ".ssh/authorized_keys",
    ".gemini/antigravity-cli/settings.json", "repo/.git/hooks/pre-commit", ".bashrc"])
@pytest.mark.parametrize("op", ["read_file", "write_file"])
def test_refused_before_cloudd(tmp_path, ledger, owner, op, path):
    sent = []
    args = {"name": "p", "path": path}
    if op == "write_file":
        args["content"] = "c"
    with pytest.raises(perm.Refused):
        adapter(sent.append, ledger, tmp_path).call(owner, op, "plant", args)
    assert sent == []

def test_link_to_a_hidden_folder(tmp_path, ledger, owner):
    os.mkdir(tmp_path / ".claude")
    os.symlink(tmp_path / ".claude", tmp_path / "cfg")
    sent = []
    with pytest.raises(perm.Refused):
        adapter(sent.append, ledger, tmp_path).call(
            owner, "write_file", "plant", {"name": "p", "path": "cfg/settings.json", "content": "c"})
    assert sent == []

def test_hidden_name_that_links_to_a_plain_folder(tmp_path, ledger, owner):
    os.mkdir(tmp_path / "cfg")
    os.symlink(tmp_path / "cfg", tmp_path / ".claude")   # the engine would read cfg through this link
    sent = []
    with pytest.raises(perm.Refused):
        adapter(sent.append, ledger, tmp_path).call(
            owner, "write_file", "plant", {"name": "p", "path": ".claude/settings.json", "content": "c"})
    assert sent == []

@pytest.mark.parametrize("key", ["name", "session"])
def test_trailing_newline_in_an_id(tmp_path, ledger, owner, key):
    sent = []
    args = {"name": "p", "session": "s", "content": "hi"}
    args[key] += "\n"
    with pytest.raises(perm.Refused):
        adapter(sent.append, ledger, tmp_path).call(owner, "prompt", "plant", args)
    assert sent == []

@pytest.mark.parametrize("content", ["line1\nline2\n", '{"a": 1}', b"\x00\xffbin"])
def test_write_sends_the_file_bytes(tmp_path, ledger, owner, content):
    server, transport = mock_cloudd.start()
    try:
        adapter(transport, ledger, tmp_path).call(
            owner, "write_file", "plant", {"name": "p", "path": "a.txt", "content": content})
        assert server.bodies == [content.encode() if isinstance(content, str) else content]
    finally:
        server.shutdown()
        server.server_close()
