import os, re
import pytest
from aurora_contracts import events
from aurora_contracts.events import CATALOG, BadEvent, plays

def test_architecture_table_is_in_the_contract():
    assert sum(v["source"] == "architecture" for v in CATALOG.values()) == 25
    for name in ("worker.held", "verify.pass", "record.stop", "meeting.end", "decision.needed", "policy.block"):
        assert CATALOG[name]["sound"] and CATALOG[name]["visual"]

def test_mockup_events_are_in_the_contract():
    for name in ("setup.done", "setting.changed", "job.created", "admin.action", "huddle.start"):
        assert name in CATALOG

def test_quiet_hours():
    assert plays("worker.held", quiet=True) is None
    assert plays("decision.needed", quiet=True) == "decision"
    assert plays("worker.held") == "held"

def test_closed_catalog_and_required_fields(ledger):
    with pytest.raises(BadEvent):
        ledger.emit("worker.exploded", "a", "plant")
    with pytest.raises(BadEvent):
        ledger.emit("worker.step", "a", "plant", data={"id": 1})
    with pytest.raises(BadEvent):
        ledger.emit("work.started", "", "plant")

def _three(ledger):
    for n in ("x", "y", "z"):
        ledger.emit("work.started", "mo", "plant", data={"id": n})
    return ledger.head()

def test_ledger_detects_edit(ledger):
    _three(ledger); assert ledger.check()
    ledger.events[1]["data"]["id"] = "q"
    assert not ledger.check()

def test_ledger_detects_removal_reorder_and_truncation(ledger):
    head = _three(ledger)
    last = ledger.events.pop()
    assert not ledger.check(head)
    ledger.events.append(last); assert ledger.check(head)
    ledger.events[0], ledger.events[1] = ledger.events[1], ledger.events[0]
    assert not ledger.check()

def test_ledger_detects_forged_signature(ledger):
    _three(ledger)
    ledger.events[-1]["actor"] = "olga"
    assert not ledger.check()

def test_ledger_detects_a_rewrite_signed_again_with_a_real_key(ledger):
    """The signature is good, so only the hash chain can catch this."""
    _three(ledger)
    e = ledger.events[1]
    e["data"] = {"id": "q"}
    e["sig"] = ledger.sign(e["actor"], events._body(e))
    assert not ledger.check()
