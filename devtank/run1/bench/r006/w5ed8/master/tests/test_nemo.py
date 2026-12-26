import pytest
from aurora_contracts import ContractError
from aurora_contracts.adapters.nemo import screen


def test_fails_closed():
    assert screen("hi", lambda t: True) == "hi"
    for rail in (lambda t: False, lambda t: "yes", lambda t: 1 / 0):
        with pytest.raises(ContractError):
            screen("hi", rail)
