import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from aurora_contracts import events, gate, permissions as perm

@pytest.fixture
def ledger():
    return events.Ledger(*events.hmac_keys())

@pytest.fixture
def owner():
    return perm.Principal("olga", "Owner", clearance="restricted")

@pytest.fixture
def member():
    return perm.Principal("mo", "Member", desktops=frozenset({"plant"}))

@pytest.fixture
def g():
    return gate.Gate()
