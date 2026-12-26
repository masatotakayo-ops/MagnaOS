"""One typed payload per event, written out here by hand so a loosened catalog fails."""
import pytest
from aurora_contracts.events import CATALOG, PAYLOADS, BadEvent, check_payload

# (required fields, optional fields); several entries of one event are alternative shapes
GOOD = [
 ("worker.started", {"id": "a", "name": "n"}), ("worker.step", {"id": "a", "index": 1, "total": 2, "label": "l"}),
 ("worker.held", {"id": "a", "effect": "e"}), ("worker.released", {"id": "a"}), ("worker.takeover", {"id": "a"}),
 ("worker.handback", {"id": "a"}), ("worker.done", {"id": "a"}), ("worker.click", {"id": "a"}),
 ("verify.pass", {"id": "a"}, {"name": "n"}), ("verify.fail", {"id": "a"}),
 ("record.start", {"at": 1}), ("record.step", {"label": "l"}, {"index": 1}), ("record.blocked", {"reason": "r"}, {"label": "l"}),
 ("record.stop", {"steps": 1}, {"seconds": 1.5, "discarded": True}), ("record.discard", {"steps": 1}), ("record.mic", {"on": True}),
 ("workflow.created", {"id": "a", "name": "n"}, {"steps": ["s"]}), ("workflow.scheduled", {"id": "a", "when": None}, {"next": "t"}),
 ("workflow.run", {"id": "a"}, {"name": "n"}),
 ("workspace.switch", {"name": "n"}, {"from": "f", "index": 1}), ("workspace.mode", {"mode": "m"}, {"src": "s"}),
 ("decision.needed", {"source": "s"}, {"id": "a"}), ("decision.needed", {"title": "t", "body": "b", "source": "s"}),
 ("decision.done", {"id": "a", "outcome": "o"}), ("decision.done", {"name": "n", "by": "b"}),
 ("work.started", {"id": "a"}, {"name": "n"}), ("budget.warn", {"id": "a", "used": 1, "cap": 1.5}),
 ("policy.block", {"id": "a", "rule": "r"}),
 ("meeting.join", {"id": "a", "name": "n", "plat": "p"}), ("meeting.end", {"id": "a", "name": "n"}), ("meeting.notetaker", {"id": "a"}),
 ("huddle.start", {"where": "w", "hid": "h", "ppl": ["p"], "ags": [], "src": "s"}), ("huddle.end", {"hid": "h"}, {"src": "s"}),
 ("message.post", {"group": "g"}), ("group.created", {"name": "n"}), ("reaction.add", {}),
 ("inbox.reply", {"id": "a", "to": "t"}), ("calendar.book", {"id": "a", "name": "n"}),
 ("artifact.created", {"id": "a", "name": "n", "type": "t"}),
 ("setting.changed", {"key": "k", "value": False}, {"from": True, "src": "s"}),
 ("setup.done", {"path": "p", "workspace": "w", "airgap": False, "values": {}, "done": [], "skipped": ["x"], "written": 1}),
 ("company.renamed", {"from": "a", "to": "b"}, {"src": "s"}), ("airgap.on", {"src": "s"}), ("airgap.off", {"src": "s"}),
 ("engine.connected", {"id": "a", "name": "n"}), ("store.installed", {"id": "a", "name": "n"}),
 ("window.resize", {"id": "a", "w": 1, "h": 2}),
 ("job.created", {"id": "a"}), ("job.cancelled", {"id": "a"}), ("job.failed", {"id": "a"}),
 ("admin.action", {"component": "c", "op": "o"}), ("admin.action", {"cat": "c", "act": "a", "obj": ""}, {"src": "s"}),
]
IDS = ["%s-%d" % (g[0], i) for i, g in enumerate(GOOD)]
ANY = ("value", "from")          # setting.changed carries any JSON value

def wrong(name, value, event):
    if event == "setting.changed" and name in ANY:
        return [object(), float("nan")]
    if value is None or isinstance(value, str):
        return [7, ["x"]]
    if isinstance(value, bool):
        return [1, "true"]
    if isinstance(value, int):
        return ["7", True] + ([] if name in ("used", "cap", "seconds") else [1.5])
    if isinstance(value, float):
        return ["1", True, float("inf")]
    if isinstance(value, list):
        return ["x", [1]]
    return [[], "x", {"a": object()}]

def refused(event, data):
    with pytest.raises(BadEvent):
        check_payload(event, data)

@pytest.mark.parametrize("case", GOOD, ids=IDS)
def test_payload_types(case, ledger):
    event, need, opt = case[0], case[1], case[2] if len(case) > 2 else {}
    full = dict(need, **opt)
    ledger.emit(event, "mo", "plant", data=full)
    check_payload(event, dict(need))
    for k in need:
        refused(event, {f: v for f, v in full.items() if f != k})
    for k, v in full.items():
        for bad in wrong(k, v, event):
            refused(event, dict(full, **{k: bad}))
    refused(event, dict(full, surprise=1))

def test_every_event_has_a_typed_payload_and_keeps_its_required_fields():
    assert set(PAYLOADS) == set(CATALOG) == {g[0] for g in GOOD}
    for event, spec in CATALOG.items():
        assert all(set(spec["required"]) <= set(shape) for shape in PAYLOADS[event]), event
        assert len(PAYLOADS[event]) == sum(g[0] == event for g in GOOD), event

def test_number_field_accepts_an_integer_and_nullable_accepts_text():
    check_payload("budget.warn", {"id": "a", "used": 0.9, "cap": 1})
    check_payload("workflow.scheduled", {"id": "a", "when": "Daily", "next": None})

@pytest.mark.parametrize("data", [[], "", 0, ["id"]])
def test_payload_must_be_an_object(data, ledger):
    with pytest.raises(BadEvent):
        ledger.emit("reaction.add", "mo", "plant", data=data)
