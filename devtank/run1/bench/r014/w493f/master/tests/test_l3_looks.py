"""L3 in the dark theme, the light theme, and a second Scape. Theme and sky are chosen by typing the
mockup's own commands; the story, the event order, and the bell, glow, and sweep are the same in each."""
import pytest
from test_l3 import ORDER, run

# name: (theme command, sky command, stored theme id, dark?)
LOOKS = {"signature-dark": ("Magna Signature", "Night", "signature", True),
         "signature-light": ("Magna Signature", "Day", "signature", False),
         "japan-light": ("Japan Scape", "Day", "japan", False),
         "japan-dark": ("Japan Scape", "Night", "japan", True)}

@pytest.fixture(scope="module", params=list(LOOKS))
def look(request):
    theme, sky, stored, dark = LOOKS[request.param]
    with pytest.MonkeyPatch.context() as m:
        m.setenv("AURORA_LOOK", theme + ";" + sky)
        return run("real"), stored, dark

def test_the_look_really_changed(look):
    out, stored, dark = look
    assert out["look"]["theme"] == stored
    assert (out["shots"]["card"]["bg"] < 0.18) is dark, out["shots"]["card"]

def test_story_and_events(look):
    out = look[0]
    assert [e["type"] for e in out["obs"]["events"]] == ORDER
    assert out["sentBefore"] == 0 and out["sentAfter"] == 1 and out["job"]["state"] == "done"
    assert out["chainOk"] and out["errors"] == []

def test_bell_glow_and_sweep_are_drawn(look):
    o = look[0]["obs"]
    assert o["bell"] == 2
    assert [(g["win"], g["hasJob"]) for g in o["glow"]] == [("work", True)]
    assert [(s["win"], s["hasJob"], s["bar"]) for s in o["sweep"]] == [("work", True, False)]
    assert sorted(d["cls"] for d in o["drawn"]) == ["chor-ring", "chor-ring", "chor-sweep", "chor-wedge"]
    assert all(d["ok"] for d in o["drawn"]), o["drawn"]

def test_the_held_send_can_be_read(look):
    """WCAG's 3 to 1 floor, measured on the pixels of the Decide card."""
    shots = look[0]["shots"]
    assert all(shots[k]["ratio"] >= 3 for k in ("title", "body", "button")), shots
