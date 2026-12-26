import os
import pytest
from aurora_contracts import ContractError
from aurora_contracts.adapters import agentverse as av


def test_unauthenticated_never_reaches_it():
    seen = []
    with pytest.raises(ContractError):
        av.forward(lambda *a: seen.append(a), None, "GET", "/api/setup")
    assert seen == []


def test_dangling_symlink_blocked(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    os.symlink(tmp_path / "outside", root / "link")
    for rel in ("link", "../x", "/etc/passwd"):
        with pytest.raises(ContractError):
            av.safe_path(root, rel)
    assert av.safe_path(root, "a.txt").endswith("a.txt")
