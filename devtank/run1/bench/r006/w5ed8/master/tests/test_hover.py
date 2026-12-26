import os
import pytest
from aurora_contracts import ContractError
from aurora_contracts.adapters.hover import verdict


def test_keywords_cannot_release_an_effect():
    assert verdict(True, False) == "hold"
    assert verdict(False, True) == "hold"
    assert verdict(False, False) == "allow"
