"""Work, Decide, and Ledger show the server and nothing else (real headless Chromium, mock sign-in)."""
import json, os, re, subprocess, threading, time
import pytest
from aurora_slice.core import load_story
from aurora_slice.server import make

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = re.compile(r"WO-\d{4}|Line 3 yield recovery|oven zone|Shift handover|supplier scan|Board brief|\bMei\b|Scheduled 8|Decide [1-9]|Now [1-9]")

@pytest.fixture(scope="module")
def seen():
    story = load_story()
    s = make(0, story)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        p = subprocess.run(["node", os.path.join(HERE, "screens_mock.js"), "http://127.0.0.1:%d" % s.server_port,
                            s.realm.token("lena", now=time.time()), story["request"]],
                           capture_output=True, text=True, timeout=150)
    finally:
        s.shutdown()
    assert p.returncode == 0, p.stderr
    out = json.loads(p.stdout)
    out["server"] = {j: o.state for j, o in s.app.jobs.items()}
    return out

@pytest.mark.parametrize("screen", ["work", "decide", "ledger"])
def test_a_screen_with_no_server_data_shows_no_sample_data(seen, screen):
    text = seen["empty"][screen]
    assert text and not SAMPLE.search(text), SAMPLE.search(text)

def test_a_queued_job_cannot_become_done_on_the_page(seen):
    assert seen["server"] == {"J1": "queued"} and seen["card"] == "waiting" and seen["column"] == "waiting"

def test_a_reload_shows_the_waiting_decision_and_the_signed_entries(seen):
    assert seen["ok"] == 1 and "D1" not in seen["empty"]["decide"]
    assert "job.created" in seen["ledger"] and "Every signature verifies" in seen["ledger"] and seen["errors"] == []
