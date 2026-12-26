import os
import pytest
from aurora_contracts import ContractError
from aurora_contracts.adapters import freefall as ff


def test_refused_calls_never_sent():
    seen = []
    send = lambda *a: seen.append(a)
    for tool, line in [("freefall_run_task", ""), ("freefall_point", ""), ("freefall_decide", ""),
                       ("freefall_set_mode", ""), ("freefall_act", "point 1"),
                       ("freefall_act", "task add x"), ("freefall_act", "click 1\nclick 2")]:
        with pytest.raises(ContractError):
            ff.relay(send, tool, line)
    assert seen == []
    ff.relay(send, "freefall_act", "click 1")
    assert seen == [("freefall_act", "click 1")]
