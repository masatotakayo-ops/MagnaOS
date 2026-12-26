"""Drift checks against the pinned sources. Skipped on a checkout without them."""
import os, subprocess, sys
import pytest
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLONES, RUN = os.environ.get("AURORA_CLONES"), os.environ.get("AURORA_RUN")

def run(*argv):
    r = subprocess.run([sys.executable, "-B"] + list(argv), capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr

@pytest.mark.skipif(not (CLONES and RUN), reason="set AURORA_CLONES and AURORA_RUN")
def test_component_sources_still_offer_every_operation():
    run(os.path.join(HERE, "tools", "extract_surface.py"), CLONES,
        os.path.join(RUN, "bench/r004/wf96e/keycloak-openapi.json"), "--check")

@pytest.mark.skipif(not RUN, reason="set AURORA_RUN")
def test_events_and_settings_still_match_the_spec():
    run(os.path.join(HERE, "tools", "build_data.py"), RUN, "--check")

@pytest.mark.skipif(not CLONES, reason="set AURORA_CLONES")
def test_nocas_own_parser_accepts_every_command_we_build(monkeypatch):
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    monkeypatch.syspath_prepend(os.path.join(CLONES, "NOCA", "agent", "src"))
    from noca_agent import cli
    from aurora_contracts.adapters import Noca
    ad = Noca(None, None, None)
    values = {"task_id": "t1", "query": "-x open mail", "mode": "sequential", "after": 0,
              "request_id": "r1", "decision": "approve"}
    for op in ad.ops:
        argv = ad.build(op, {k: values[k] for k in op.params})["argv"][1:]
        ns = cli.build_parser().parse_args(argv)
        assert not getattr(ns, "approve_tools", False)

def _playwright():
    try:
        root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
        return os.path.isdir(os.path.join(root, "playwright"))
    except OSError:
        return False

@pytest.mark.skipif(not (RUN and _playwright()), reason="set AURORA_RUN; needs node and playwright")
def test_setting_defaults_still_match_the_mockup(tmp_path):
    out = str(tmp_path / "d.json")
    r = subprocess.run(["node", os.path.join(HERE, "tools", "extract_defaults.js"),
                        os.path.join(RUN, "bench/spec"), out], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    with open(out) as a, open(os.path.join(HERE, "aurora_contracts/data/mockup_defaults.json")) as b:
        assert a.read() == b.read()
