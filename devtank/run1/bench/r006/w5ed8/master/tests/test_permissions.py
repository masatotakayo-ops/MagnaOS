import os
import pytest
from aurora_contracts import ContractError
from aurora_contracts.permissions import decide, EFFECTS

OWNER = {"role": "owner"}


def test_deny_by_default():
    assert decide(None, "read") == "deny"
    assert decide(OWNER, "unknown") == "deny"
    assert decide({"role": "viewer"}, "send") == "deny"


def test_effects_held_until_a_person_approves():
    for action in EFFECTS:
        assert decide(OWNER, action) == "hold"
        assert decide(OWNER, action, {"role": "owner", "agent": True}) == "hold"
        assert decide(OWNER, action, OWNER) == "allow"
