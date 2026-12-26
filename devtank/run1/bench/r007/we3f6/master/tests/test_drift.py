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

@pytest.mark.skipif(not (RUN and os.environ.get("AURORA_BROWSER")), reason="set AURORA_RUN and AURORA_BROWSER=1 (node and playwright)")
def test_mockup_still_shows_these_defaults(tmp_path):
    out = str(tmp_path / "d.json")
    tools = os.path.join(HERE, "tools")
    r = subprocess.run(["node", os.path.join(tools, "dump_defaults.js"), os.path.join(RUN, "bench/spec/mockup.html"), out],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    with open(out) as a, open(os.path.join(tools, "mockup_defaults.json")) as b:
        assert a.read() == b.read()
