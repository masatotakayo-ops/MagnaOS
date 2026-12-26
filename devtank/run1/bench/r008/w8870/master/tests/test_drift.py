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

@pytest.mark.skipif(not CLONES, reason="set AURORA_CLONES")
def test_mock_routes_still_match_cloudd():
    run(os.path.join(HERE, "tools", "extract_routes.py"), CLONES, "--check")

@pytest.mark.skipif(not RUN, reason="set AURORA_RUN")
def test_mockup_emits_still_match():
    import json
    out = subprocess.run([sys.executable, "-B", os.path.join(HERE, "tools", "mockup_emits.py"),
                          os.path.join(RUN, "bench/spec/mockup.html")], capture_output=True, text=True, check=True).stdout
    with open(os.path.join(HERE, "tests", "mockup_emits.json")) as f:
        assert json.loads(out) == json.load(f)

@pytest.mark.skipif(not RUN, reason="set AURORA_RUN")
def test_mockup_sites_still_evaluate_the_same():
    """Needs node. Fails when a payload expression in the mockup changes."""
    import json, sys
    sys.path.insert(0, os.path.join(HERE, "tools"))
    from mockup_sites import sites
    with open(os.path.join(RUN, "bench/spec/mockup.html")) as f:
        now = sites(f.read())
    with open(os.path.join(HERE, "tests", "mockup_sites.json")) as f:
        assert now == [[s["line"], s["event"], s["expr"]] for s in json.load(f)]

@pytest.mark.skipif(not RUN, reason="set AURORA_RUN")
def test_mockup_demo_events_still_match():
    """Needs node."""
    import json
    out = subprocess.run(["node", os.path.join(HERE, "tools", "sample_sites.js"), os.path.join(RUN, "bench/spec/mockup.html"), "--demo"],
                         capture_output=True, text=True, check=True).stdout
    with open(os.path.join(HERE, "tests", "mockup_demo.json")) as f:
        was = json.load(f)
    strip = lambda rows: [(d["event"], sorted((k, v) for k, v in d["data"].items() if k != "at")) for d in rows]
    assert strip(json.loads(out)) == strip(was)
