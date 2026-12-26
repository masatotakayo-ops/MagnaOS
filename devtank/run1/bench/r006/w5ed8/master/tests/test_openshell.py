import os
import pytest
from aurora_contracts import ContractError
from aurora_contracts.adapters.openshell import sandbox_spec


def test_no_secrets_no_open_network():
    assert sandbox_spec({"LANG": "C"})["egress"] == []
    with pytest.raises(ContractError):
        sandbox_spec({"MODEL_api_key": "x"})
    with pytest.raises(ContractError):
        sandbox_spec({}, ["*"])
