"""The card law: what Work says about a server job is what /state says, on load too, and no demo timer can move it."""
import json, os, subprocess, threading, time
from aurora_slice.core import load_story
from aurora_slice.server import make

HERE = os.path.dirname(os.path.abspath(__file__))

def test_a_queued_job_is_never_shown_as_done(tmp_path):
    story = load_story()
    s = make(0, story, str(tmp_path))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        p = subprocess.run(["node", os.path.join(HERE, "cards.js"), "http://127.0.0.1:%d" % s.server_port,
                            s.realm.token(story["person"]["id"], now=time.time()), story["request"]],
                           capture_output=True, text=True, timeout=200)
        assert p.returncode == 0, p.stderr
        out = json.loads(p.stdout)
        assert s.app.jobs["J1"].state == "queued"
    finally:
        s.shutdown()
    for when in ("asked", "forced", "reloaded"):
        assert out[when] and out[when]["s"] == "waiting", (when, out)
        assert out[when]["sim"] and out[when]["g"] >= 5, (when, out)   # outside both mockup timers
    assert out["decideAfterReload"] is True and out["errors"] == []
