import os
import pytest
from aurora_contracts import ContractError
from aurora_contracts.adapters import noca
from aurora_contracts.events import EVENTS


def test_translation():
    assert noca.translate({"kind": "verdict", "ok": True}) == "verify.pass"
    assert noca.translate({"kind": "verdict", "ok": "no"}) == "verify.fail"
    assert noca.translate({"kind": "approval_request"}) == "worker.held"
    assert set(noca.MAP.values()) <= set(EVENTS)
    with pytest.raises(ContractError):
        noca.translate({"kind": "other"})
