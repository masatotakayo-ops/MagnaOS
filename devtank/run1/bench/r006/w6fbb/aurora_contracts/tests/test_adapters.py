"""One section per adopted component, plus the boundary law over every operation."""
import json, os, pytest
from helpers import *
from aurora_contracts.adapters import NAMES, load
from aurora_contracts.adapters import agentverse, noca, hover
from aurora_contracts.permissions import Denied, Gate

HERE = os.path.dirname(__file__)

def verb(line):     # stand-in; test_pins runs Freefall's real parser
    return line.split()[0] if line.split() else None

def make(name, **kw):
    r, g = Recorder(), Gate()
    if name == "freefall":
        kw.setdefault("parse_verb", verb)
    return load(name)(g, r, **kw), g, r

def test_ten_components():
    assert len(NAMES) == 10 and {load(n).name for n in NAMES} == set(NAMES)
    assert all(load(n).version and load(n).OPS for n in NAMES)

@pytest.mark.parametrize("name", NAMES)
def test_boundary_law(name):
    a, g, r = make(name)
    with pytest.raises(Denied):
        a.call(OWNER, "plant", "not.listed", {})
    for op, spec in a.OPS.items():
        assert spec.kind in ("read", "act", "refuse") and (spec.kind == "act") == bool(spec.effects), op
        if spec.kind == "read":
            with pytest.raises(Denied):
                a.call(GUEST, "plant", op, {})
        else:           # no permit, or refused: nothing reaches the component
            with pytest.raises(Denied, match="not forwardable" if spec.kind == "refuse" else None):
                a.call(OWNER, "plant", op, {"name": "p", "path": "f"})
    assert r.calls == []

def go(a, g, op, args, actor=MEMBER):
    t = a.permit(actor, "plant", op, args, SAFE)
    if t.verdict == "hold":
        g.approve(t, ADMIN)
    return a.call(actor, "plant", op, args, permit=t)

def test_agentverse_paths(tmp_path):
    root, out = tmp_path / "p", tmp_path / "outside"
    root.mkdir(); os.symlink(out, root / "dangling")
    a, g, r = make("agentverse", projects={"p": ("plant", str(root)), "f": ("finance", str(root))})
    for bad in ("dangling", "../x", "/etc/passwd", ""):
        with pytest.raises(Denied):
            go(a, g, "files.write", {"name": "p", "path": bad})
    assert go(a, g, "files.write", {"name": "p", "path": "notes.txt"}) == "ok"
    for seg in ("..", "a/b", "a%2e", ""):
        with pytest.raises(Denied):
            go(a, g, "projects.delete", {"name": seg})
    assert len(r.calls) == 1 and r.calls[0][1]["path"] == os.path.realpath(root / "notes.txt")
    with pytest.raises(Denied):     # a plant member cannot reach a finance project
        go(a, g, "files.write", {"name": "f", "path": "notes.txt"})
    with pytest.raises(Denied):
        a.call(OWNER, "plant", "internal.any", {})

def test_noca_pause_stays_on_and_cannot_verify():
    a, g, r = make("noca")
    for args in ({"flags": ["--approve-tools"]}, {"approve_tools": True}):
        with pytest.raises(Denied):
            go(a, g, "run", args)
    with pytest.raises(Denied):
        go(a, g, "approve", {})
    assert go(a, g, "approve", {"request_id": "r1"}) == "ok" and len(r.calls) == 1
    saved = json.load(open(os.path.join(HERE, "fixtures/noca_events.json")))
    got = noca.translate(saved)
    assert {"worker.started", "worker.step", "worker.held", "worker.released"} <= set(got)
    assert not any(n.startswith("verify.") or n == "worker.done" for n in got)

def test_openshell_never_returns_secrets():
    a, *_ = make("openshell")
    assert a.OPS["secret.reveal"].kind == a.OPS["provider.credentials"].kind == "refuse"

def test_freefall_one_visible_step():
    a, g, r = make("freefall")
    for lines in (["click 1 2", "type x"], ["point the button"], ["task add x"], ["type a\nclick 1 2"], [""]):
        with pytest.raises(Denied):
            go(a, g, "freefall_act", {"lines": lines})
    assert go(a, g, "freefall_act", {"lines": ["click 640 360"]}) == "ok"
    for op in ("freefall_run_task", "freefall_point", "freefall_decide", "freefall_set_mode"):
        with pytest.raises(Denied):
            a.call(OWNER, "plant", op, {})
    assert len(r.calls) == 1

def test_skyfall_nine_tools():
    ops = load("skyfall").OPS
    assert sorted(ops) == sorted("look screenshot click type press scroll drag open stop".split())
    assert [k for k, v in ops.items() if v.kind == "read"] == ["look", "screenshot"]

def test_hover_only_tightens():
    assert [hover.hint(x) for x in ("Allow", "ask", "block", "???", None)] == ["allow", "hold", "block", "hold", "hold"]

def test_buzz_rules():
    a, g, r = make("buzz")
    for op, args in (("channel.create", {"type": "group"}),
                     ("channel.create", {"type": "stream", "classification": "restricted", "visibility": "open"}),
                     ("dm.open", {"others": list(range(9))})):
        with pytest.raises(Denied):
            go(a, g, op, args)
    go(a, g, "dm.open", {"others": list(range(8))})
    t = a.permit(AGENT, "plant", "message.post", {"text": "hi"}, SAFE)
    assert t.verdict == "hold" and len(r.calls) == 1

def test_livekit_recording_needs_all_consent():
    a, g, r = make("livekit")
    for args in ({"present": ["a", "b"], "consented": ["a"]}, {"present": [], "consented": []}):
        with pytest.raises(Denied):
            go(a, g, "record.start", args)
    go(a, g, "record.start", {"present": ["a"], "consented": ["a"]})
    assert len(r.calls) == 1

def test_keycloak_calls_exist_in_published_reference():
    have = set(json.load(open(os.path.join(HERE, "fixtures/keycloak_admin_paths.json"))))
    for op in load("keycloak").OPS.values():
        assert op.wire in have, op.wire

def test_tauri_shell_has_no_effects():
    a, g, r = make("tauri")
    with pytest.raises(Denied):
        go(a, g, "capability.add", {"permissions": ["shell:allow-execute"]})
    assert a.OPS["shell.exec"].kind == a.OPS["fs.write"].kind == "refuse"
