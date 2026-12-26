import os
import pytest
from aurora_contracts import ContractError
from aurora_contracts.adapters.keycloak import principal


def test_group_mapping():
    assert principal({"sub": "1", "groups": ["aurora-members", "aurora-admins"]})["role"] == "admin"
    assert principal({"sub": "1", "groups": ["other"]})["role"] == "guest"
    with pytest.raises(ContractError):
        principal({"groups": ["aurora-owners"]})
