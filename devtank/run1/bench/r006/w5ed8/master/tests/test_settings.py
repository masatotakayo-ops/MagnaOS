import os
import pytest
from aurora_contracts import ContractError
from aurora_contracts.settings import Setting, resolve


def test_order():
    s = Setting("theme", "dark")
    assert resolve(s) == "dark"
    assert resolve(s, desktop="a") == "a"
    assert resolve(s, person="b", desktop="a") == "b"
    assert resolve(s, person="b", policy="c") == "c"


def test_refusals():
    with pytest.raises(ContractError):
        resolve(Setting("x", 1), person="one")
    with pytest.raises(ContractError):
        resolve(Setting("x", 1, lockable=False), policy=2)
    with pytest.raises(ContractError):
        Setting("x", 1, held_by="buzz")
