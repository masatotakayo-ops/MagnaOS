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
GOOD = {"str": "a", "int": 1, "num": 1.5, "bool": True, "list": [], "obj": {}, "scalar": "a"}
BAD = {"str": 7, "int": "1", "num": True, "bool": "yes", "list": "a", "obj": [], "scalar": []}
PIN = "647739fc5ca74636fe2695dae3497fa98a585336c88e885f61a0e58a919fdfbc"

def _good(name):
    return {k: GOOD[t.rstrip("?").split("|")[0]] for k, t in CATALOG[name]["fields"].items() if not t.endswith("?")}

def test_field_names_and_types_are_pinned():
    blob = json.dumps({k: v["fields"] for k, v in CATALOG.items()}, sort_keys=True).encode()
    assert hashlib.sha256(blob).hexdigest() == PIN, "payload contract changed: review, then update PIN"
    assert [k for k, v in CATALOG.items() if not v["required"]] == []   # no event is empty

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

# ---- every emit site in the mockup, no exceptions --------------------------------------------------
def _load(name):
    with open(os.path.join(os.path.dirname(__file__), name)) as f:
        return json.load(f)

def test_every_mockup_emit_site_passes_the_payload_check():
    """mockup_sites.json: each site's payload, evaluated with hand-written values (tools/sample_sites.js)."""
    sites, refused = _load("mockup_sites.json"), []
    for s in sites:
        try:
            events.check_payload(s["event"], s["data"])
        except BadEvent as e:
            refused.append((s["line"], str(e)))
    assert refused == []
    listed = sorted((line, name) for name, at in _load("mockup_emits.json").items() for line, _keys in at)
    assert sorted((s["line"], s["event"]) for s in sites) == listed     # no site left out

def test_every_demo_event_in_the_mockup_passes_the_payload_check():
    """The demo commands send through one generic site, AUR.emit(k,d). mockup_demo.json holds what each sends."""
    demo, refused = _load("mockup_demo.json"), []
    for d in demo:
        try:
            events.check_payload(d["event"], d["data"])
        except BadEvent as e:
            refused.append(str(e))
    assert refused == [] and len(demo) == 21

@pytest.mark.parametrize("name,data", [("job.created", {"wo": "WO-1", "from": "inbox"}), ("job.created", {"from": "meeting", "n": 2}),
    ("decision.needed", {"title": "t", "body": "b", "source": "toast"}), ("decision.done", {"name": "n", "by": "reaction"}),
    ("reaction.add", {})])
def test_the_old_mockup_shapes_stay_refused(name, data):
    with pytest.raises(BadEvent):
        events.check_payload(name, data)
