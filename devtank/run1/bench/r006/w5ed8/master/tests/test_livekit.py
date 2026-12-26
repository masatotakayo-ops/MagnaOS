import os
import pytest
from aurora_contracts import ContractError
from aurora_contracts.adapters import livekit as lk


def test_visible_agent_and_consent():
    assert lk.agent_grant("r", "a")["hidden"] is False
    assert lk.start_recording(["a", "b"], ["a", "b"])
    with pytest.raises(ContractError):
        lk.start_recording(["a", "b"], ["a"])
