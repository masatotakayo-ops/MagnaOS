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

# ---- typed payloads ------------------------------------------------------------------------------
import hashlib, json
GOOD = {"str": "a", "int": 1, "num": 1.5, "bool": True, "strs": [], "obj": {}, "scalar": "a"}
BAD = {"str": 7, "int": "1", "num": True, "bool": "yes", "strs": [1], "obj": [], "scalar": []}
PIN = "77d9288b59df45b914f93b557622df27823c4ac8173819c1845b0e06487838b0"

def _good(name):
    return {k: GOOD[t.rstrip("?").split("|")[0]] for k, t in CATALOG[name]["fields"].items() if not t.endswith("?")}

def test_field_names_and_types_are_pinned():
    blob = json.dumps({k: v["fields"] for k, v in CATALOG.items()}, sort_keys=True).encode()
    assert hashlib.sha256(blob).hexdigest() == PIN, "payload contract changed: review, then update PIN"
    assert [k for k, v in CATALOG.items() if not v["required"]] == []

@pytest.mark.parametrize("name", sorted(CATALOG))
def test_payload_is_typed(name, ledger):
    good = _good(name)
    ledger.emit(name, "a", "plant", data=good)
    for k in good:
        with pytest.raises(BadEvent):
            ledger.emit(name, "a", "plant", data={x: v for x, v in good.items() if x != k})
    for k, t in CATALOG[name]["fields"].items():
        with pytest.raises(BadEvent):
            ledger.emit(name, "a", "plant", data=dict(good, **{k: BAD[t.rstrip("?").split("|")[0]]}))
    with pytest.raises(BadEvent):
        ledger.emit(name, "a", "plant", data=dict(good, surprise=1))
    assert len(ledger.events) == 1

def test_nullable_only_where_declared(ledger):
    ledger.emit("workflow.scheduled", "a", "plant", data={"id": "w", "when": None, "next": None})
    with pytest.raises(BadEvent):
        ledger.emit("workflow.scheduled", "a", "plant", data={"id": None, "when": None, "next": None})

def test_every_mockup_emit_site_fits_the_contract():
    with open(os.path.join(os.path.dirname(__file__), "mockup_emits.json")) as f:
        seen = json.load(f)
    misfits = set()
    assert sum(len(v) for v in seen.values()) == 51
    for name, sites in seen.items():
        need, allowed = set(CATALOG[name]["required"]), set(CATALOG[name]["fields"])
        for _line, keys in sites:
            assert keys is not None, name
            if not need <= set(keys) <= allowed:
                misfits.add((name, tuple(sorted(keys))))
    assert misfits == set()

@pytest.mark.parametrize("data", [[], "", 0, ["id"]])
def test_payload_must_be_an_object(data, ledger):
    with pytest.raises(BadEvent):
        ledger.emit("work.started", "mo", "plant", data=data)

@pytest.mark.parametrize("name,data", [
    ("budget.warn", {"id": "a", "used": float("nan"), "cap": 1}),
    ("budget.warn", {"id": "a", "used": 1, "cap": float("inf")}),
    ("setup.done", {"path": "p", "workspace": "w", "airgap": False, "values": {"x": object()},
                    "done": [], "skipped": [], "written": 1}),
    ("huddle.start", {"where": "w", "hid": "h", "ppl": [1], "ags": [], "src": "s"}),
])
def test_values_a_client_cannot_read_are_refused(name, data, ledger):
    with pytest.raises(BadEvent):
        ledger.emit(name, "a", "plant", data=data)
