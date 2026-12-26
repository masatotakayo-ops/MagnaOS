import os
import pytest
from aurora_contracts import ContractError
from aurora_contracts.adapters.livekit_agents import check_packages


def test_blocked_package():
    assert check_packages(["livekit-agents"]) == ["livekit-agents"]
    with pytest.raises(ContractError):
        check_packages(["LiveKit_Local_Inference"])
