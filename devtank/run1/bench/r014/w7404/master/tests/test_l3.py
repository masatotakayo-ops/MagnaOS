"""L3: the slice emits the contract events in order and the mockup reacts. Real headless Chromium."""
import json, os, subprocess, threading, time
import pytest
from aurora_contracts import events
from aurora_slice.core import load_story
from aurora_slice.server import make

HERE = os.path.dirname(os.path.abspath(__file__))
SLICE = os.path.join(os.path.dirname(HERE), "aurora_slice")
# Written by hand from the job model's MOVES table before the first run.
ORDER = ["job.created", "decision.needed", "decision.done", "worker.started", "worker.step", "worker.step",
         "worker.held", "decision.needed", "decision.done", "worker.released", "worker.done", "verify.pass"]

def run(mode, *look):
    story = load_story()
    s = make(0, story)
    if mode == "replan":                 # the source can no longer be read when the checker looks
        real_verify = s.app.verify
        def verify(*a):
            s.app.noca_mock.source = lambda: {}
            return real_verify(*a)
        s.app.verify = verify
    threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        p = subprocess.run(["node", os.path.join(SLICE, "browser_check.js"), "http://127.0.0.1:%d" % s.server_port,
                            s.realm.token("lena", now=time.time()), mode, story["request"], *look],
                           capture_output=True, text=True, timeout=120)
    finally:
        s.shutdown()
    assert p.returncode == 0, p.stderr
    out = json.loads(p.stdout)
    if os.environ.get("AURORA_OUT"):
        with open(os.path.join(os.environ["AURORA_OUT"], mode + ".json"), "w") as f:
            json.dump(out, f, indent=1)
    return out

@pytest.fixture(scope="module")
def real():
    return run("real")

def test_events_reach_the_browser_in_contract_order(real):
    seen = real["obs"]["events"]
    assert [e["type"] for e in seen] == ORDER
    for e in seen:
        events.check_payload(e["type"], e["data"])
    assert [e for e in real["ledger"] if e["type"] != "admin.action"] == seen
    assert real["chainOk"] and real["errors"] == []

def test_hold_waits_for_a_person(real):
    assert real["sentBefore"] == 0 and real["sentAfter"] == 1
    assert real["job"]["state"] == "done" and real["job"]["evidence"]

def test_bell_glow_and_sweep(real):
    o = real["obs"]
    assert o["bell"] == 2 and real["held"]["card"]
    assert [(g["win"], g["hasJob"]) for g in o["glow"]] == [("work", True)] and "245,158,11" in o["glow"][0]["color"]
    assert [(s["win"], s["hasJob"], s["bar"]) for s in o["sweep"]] == [("work", True, False)]
    assert real["ended"] and ("Done" in real["ended"]["text"] or real["ended"]["column"] == "done")

def test_control_events_alone_do_not_glow():
    """Same events, no job window: the glow is dropped and the sweep moves to the top bar (E0064)."""
    out = run("naive")
    assert [e["type"] for e in out["obs"]["events"]] == ORDER
    assert out["obs"]["glow"] == [] and [s["bar"] for s in out["obs"]["sweep"]] == [True]

LOOKS = {"dark": ("signature", "dark"), "light": ("signature", "light"), "second Scape": ("ksa", "dark")}

@pytest.fixture(scope="module")
def looks():
    return {name: run("real", *look) for name, look in LOOKS.items()}

@pytest.mark.parametrize("name", LOOKS)
def test_the_interface_reacts_in_every_look(looks, name):
    out, o = looks[name], looks[name]["obs"]
    assert out["errors"] == [] and [e["type"] for e in o["events"]] == ORDER and out["look"]["theme"] == LOOKS[name][0]
    assert o["bell"] == 2 and out["held"]["card"] and out["job"]["state"] == "done"
    assert [g["win"] for g in o["glow"]] == ["work"] and "245,158,11" in o["glow"][0]["color"]
    assert [(s["win"], s["bar"]) for s in o["sweep"]] == [("work", False)]

def test_the_looks_really_differ(looks):
    seen = {n: looks[n]["look"] for n in LOOKS}
    assert seen["light"]["light"] > seen["dark"]["light"] + 60, seen
    assert seen["dark"]["signature"] and not seen["second Scape"]["signature"], seen

def test_reject_by_hand_in_the_interface_sends_nothing():
    out = run("reject")
    assert out["job"]["state"] == "cancelled" and out["sent"] == 0 and out["open"] == [] and out["errors"] == [] and out["chainOk"]

def test_a_failed_check_shows_replan_in_the_interface():
    out = run("replan")
    assert out["job"]["state"] == "replan" and out["shown"] and not out["done"] and out["errors"] == []
