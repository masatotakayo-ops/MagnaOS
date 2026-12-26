"""Drift check against the pinned clones. Skipped, and reported as skipped, without them.
It proves the named interface is declared at that place, not that it behaves."""
import os, re, sys, pytest
from aurora_contracts.adapters import NAMES, load
from aurora_contracts.adapters.freefall import STEP_VERBS

BENCH = os.environ.get("AURORA_BENCH", "")
DIRS = {"agentverse": "AgentVerse-OS", "noca": "NOCA", "openshell": "OpenShell"}
need = pytest.mark.skipif(not os.path.isdir(BENCH), reason="AURORA_BENCH not set: pins not checked")

@need
@pytest.mark.parametrize("name", [n for n in NAMES if n != "keycloak"])
def test_pins(name):
    root = os.path.join(BENCH, DIRS.get(name, name))
    missing = [(op, s.pin) for op, s in load(name).OPS.items()
               if s.pin and s.pin[1] not in open(os.path.join(root, s.pin[0]), encoding="utf-8").read()]
    assert not missing
    assert any(s.pin for s in load(name).OPS.values())

@need
def test_freefall_real_parser():
    sys.path.insert(0, os.path.join(BENCH, "freefall", "src"))
    from freefall.commands import parse_line
    def v(line):
        return getattr(parse_line(line, elements=None), "verb", None)
    assert v("click 640 360") in STEP_VERBS
    assert v("point the button") not in STEP_VERBS and v("task add x") not in STEP_VERBS
