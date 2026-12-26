import os
import pytest
from aurora_contracts import ContractError
from aurora_contracts.adapters import skyfall as sf


def test_nine_tools():
    assert len(sf.TOOLS) == 9
    assert [t for t in sf.TOOLS if sf.classify(t) == "write"] == ["click", "type", "press", "scroll", "drag", "open"]
    with pytest.raises(ContractError):
        sf.classify("shell")
