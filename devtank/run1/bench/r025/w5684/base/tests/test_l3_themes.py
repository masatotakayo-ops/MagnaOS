"""L3 in light and dark, in two Scapes and the Signature theme, picked through the mockup's command bar."""
import json, os, subprocess, threading, time
import pytest
from aurora_slice.core import load_story
from aurora_slice.server import make
from test_l3 import ORDER, SLICE

# theme name in the mockup, its stored id, and the world effect its own choreography draws for this story
THEMES = {"HUMAIN Signature": ("humain", ["hm"] * 3),      # first Scape (the default)
          "KSA Scape": ("ksa", ["warm"] * 3),              # second Scape
          "Magna Signature": ("signature", [])}            # drawn on the canvas, no element to see
LOOKS = [(t, sky) for t in THEMES for sky in ("day", "night")]

@pytest.mark.parametrize("theme,sky", LOOKS, ids=["%s-%s" % (THEMES[t][0], s) for t, s in LOOKS])
def test_story_reacts_and_reads_in_each_look(theme, sky):
    story = load_story()
    s = make(0, story)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        p = subprocess.run(["node", os.path.join(SLICE, "browser_check.js"), "http://127.0.0.1:%d" % s.server_port,
                            s.realm.token("lena", now=time.time()), "real", story["request"], theme, sky],
                           capture_output=True, text=True, timeout=120)
    finally:
        s.shutdown()
    assert p.returncode == 0, p.stderr
    out = json.loads(p.stdout)
    if os.environ.get("AURORA_OUT"):
        with open(os.path.join(os.environ["AURORA_OUT"], "%s-%s.json" % (THEMES[theme][0], sky)), "w") as f:
            json.dump(out, f, indent=1)
    tid, world = THEMES[theme]
    classes = (["dark"] if sky == "night" else []) + (["signature"] if tid == "signature" else []) \
        + (["sigpaper"] if (tid, sky) == ("signature", "day") else [])
    assert out["look"] == {"theme": tid, "classes": classes}            # the theme really changed
    obs = out["obs"]
    assert [e["type"] for e in obs["events"]] == ORDER and out["errors"] == []
    assert obs["bell"] == 2 and obs["flat"] == []
    assert [(g["win"], g["hasJob"]) for g in obs["glow"]] == [("work", True)]
    assert [(x["win"], x["hasJob"], x["bar"]) for x in obs["sweep"]] == [("work", True, False)]
    assert obs["world"] == world
    assert set(out["readability"]) == {"title", "body", "approve"}
    assert min(out["readability"].values()) >= 4.5, out["readability"]   # WCAG AA, small text
    assert out["sentBefore"] == 0 and out["sentAfter"] == 1 and out["job"]["state"] == "done"
