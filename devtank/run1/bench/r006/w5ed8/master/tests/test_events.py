import os
import pytest
from aurora_contracts import ContractError
from aurora_contracts import events


def test_all_nine_and_fields():
    assert len(events.EVENTS) == 9
    for name in events.EVENTS:
        events.check({"type": name, "job": "j", "actor": "a", "at": 1})
    for bad in ({"type": "worker.other", "job": "j", "actor": "a", "at": 1},
                {"type": "worker.step", "job": "j", "at": 1}):
        with pytest.raises(ContractError):
            events.check(bad)
