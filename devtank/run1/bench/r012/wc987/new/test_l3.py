"""L3: the slice emits the contract events in order and the mockup reacts. Real headless Chromium."""
import json, os, subprocess, threading
import pytest
from aurora_contracts import events
from aurora_slice.mockrealm import token, verify
from aurora_slice.server import make

HERE = os.path.dirname(os.path.abspath(__file__))
# Written by hand from the job model's MOVES table and NocaBridge: what a held send must produce.
ORDER = ["job.created", "worker.started", "worker.step", "worker.step", "worker.held", "decision.needed",
         "decision.done", "worker.released", "worker.step", "verify.pass", "worker.done"]

def run(mode):
    s = make(0, verify=verify)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        p = subprocess.run(["node", os.path.join(HERE, "aurora_slice", "browser_check.js"),
                            "http://127.0.0.1:%d" % s.server_port, mode], capture_output=True, text=True, timeout=120,
                           env=dict(os.environ, AURORA_TOKEN=token("olga", "Member")))
    finally:
        s.shutdown()
    assert p.returncode == 0, p.stderr
    out = json.loads(p.stdout)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    with open(os.path.join(HERE, "out", mode + ".json"), "w") as f:
        json.dump(out, f, indent=1)
    return out

@pytest.fixture(scope="module")
def real():
    return run("real")

def test_events_reach_the_browser_in_contract_order(real):
    seen = real["obs"]["events"]
    assert [e["type"] for e in seen] == ORDER          # the whole stream: no extra and no repeated event
    for e in seen:
        events.check_payload(e["type"], e["data"])
    assert [e for e in real["ledger"] if e["type"] != "admin.action"] == seen
    assert real["chainOk"] and real["errors"] == []

def test_hold_waits_for_a_person(real):
    assert real["held"]["eventsSoFar"] == ORDER[:6]
    assert real["sentBefore"] == 0 and real["sentAfter"] == 1
    assert real["job"]["state"] == "done" and real["job"]["evidence"]

def test_bell(real):
    assert real["obs"]["bell"] == 1 and real["held"]["badgeAdded"] == 1 and real["held"]["approve"]

def test_held_glow_is_on_the_window_that_shows_the_job(real):
    assert [(g["win"], g["hasJob"], g["animations"]) for g in real["obs"]["glow"]] == [("work", True, 1)]
    assert "245,158,11" in real["obs"]["glow"][0]["color"]
    assert real["held"]["card"], real["held"]["cardHtml"]

def test_verified_sweep_is_on_that_window_not_the_top_bar(real):
    assert [(s["win"], s["hasJob"], s["bar"]) for s in real["obs"]["sweep"]] == [("work", True, False)]

def test_the_job_ends_up_shown_as_done(real):
    assert real["ended"] and "Done" in real["ended"]["text"] or real["ended"]["column"] == "done", real["ended"]


def test_control_events_alone_do_not_glow():
    """Same events, no job window: the mockup's handlers drop the glow and move the sweep to the bar."""
    out = run("naive")
    assert [e["type"] for e in out["obs"]["events"]] == ORDER
    assert out["obs"]["bell"] == 1 and out["obs"]["glow"] == [] and out["held"]["badgeAdded"] == 0
    assert [s["bar"] for s in out["obs"]["sweep"]] == [True]

def test_control_opening_decide_on_hold_loses_the_job_window():
    """Work and Decide are one window in the mockup: the sweep then lands on the top bar."""
    out = run("autodecide")
    assert out["held"]["windows"] == ["decide"]
    assert [s["bar"] for s in out["obs"]["sweep"]] == [True]
