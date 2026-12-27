"""One budget rule, warn when used >= aur.warn (80): at exactly 80 percent the signed Ledger and the interface carry it."""
import json, os, subprocess, threading, time
import pytest
from aurora_slice.core import load_story
from aurora_slice.server import make
from test_l3 import SLICE

@pytest.mark.parametrize("cost,warns", [(96, 1), (95.9, 0)])     # of the job's 120 credits
def test_warning_at_exactly_80_percent_in_ledger_and_interface(cost, warns):
    story = dict(load_story(), cost=cost)
    s = make(0, story)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        p = subprocess.run(["node", os.path.join(SLICE, "browser_check.js"), "http://127.0.0.1:%d" % s.server_port,
                            s.realm.token("lena", now=time.time()), "real", story["request"]],
                           capture_output=True, text=True, timeout=120)
    finally:
        s.shutdown()
    assert p.returncode == 0, p.stderr
    out = json.loads(p.stdout)
    led = [e for e in out["ledger"] if e["type"] == "budget.warn"]
    assert len(led) == warns and out["errors"] == [] and out["chainOk"] and out["job"]["state"] == "done"
    assert [e for e in out["obs"]["events"] if e["type"] == "budget.warn"] == led
    assert out["obs"]["warnBanner"] == (["Budget at 80 percent"] if warns else [])
    assert out["obs"]["warnCard"] == warns
    if warns:
        assert led[0]["data"]["used"] == pytest.approx(0.8)
        kinds = [e["type"] for e in out["ledger"]]
        assert kinds.index("budget.warn") < kinds.index("worker.started")
