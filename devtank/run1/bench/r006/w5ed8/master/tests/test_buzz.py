import os
import pytest
from aurora_contracts import ContractError
from aurora_contracts.adapters import buzz


def test_group_and_dm_limits():
    with pytest.raises(ContractError):
        buzz.group_channel("group", True)
    assert buzz.group_channel("stream", True) == "stream"
    assert len(buzz.dm_members("me", [str(i) for i in range(8)])) == 9
    with pytest.raises(ContractError):
        buzz.dm_members("me", [str(i) for i in range(9)])
