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
              "request_id": "r1", "decision": "approve", "answer": "the second one"}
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
def test_reuse_decisions_still_match_the_search_records():
    run(os.path.join(HERE, "tools", "reuse_decision.py"), RUN, "--check")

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

@pytest.mark.skipif(not (RUN and _playwright()), reason="set AURORA_RUN; needs node and playwright")
def test_every_payload_the_running_mockup_emits_passes(tmp_path):
    import json
    from aurora_contracts.events import check_payload
    page, out = tmp_path / "mockup.html", tmp_path / "events.json"
    run(os.path.join(HERE, "tools", "mockup_fix.py"), os.path.join(RUN, "bench/spec/mockup.html"), str(page))
    r = subprocess.run(["node", os.path.join(HERE, "tools", "capture_events.js"), str(page), str(out)],
                       capture_output=True, text=True, timeout=150)
    assert r.returncode == 0, r.stderr
    seen = json.loads(out.read_text())
    assert len({e["type"] for e in seen}) >= 25
    for e in seen:
        check_payload(e["type"], e["data"])

@pytest.mark.skipif(not CLONES, reason="set AURORA_CLONES")
def test_buzz_still_caps_people_not_agents_and_opens_streams_by_default():
    def read(path):
        with open(os.path.join(CLONES, "buzz", "crates", path)) as f:
            return f.read()
    from aurora_contracts.adapters import buzz
    dm = read("buzz-db/src/store/dm.rs")
    assert "pub const MAX_DM_PEOPLE: usize = %d;" % buzz.MAX_DM_PEOPLE in dm
    assert "!agents.contains(**pk)" in dm and "participants.len() == 2 && participants.contains" in dm
    assert "a group's members must be people, not agents" in read("buzz-relay/src/handlers/groups.rs")
    assert "| Self::Group => {\n                ChannelVisibility::Open" in read("buzz-core/src/channel.rs")
@pytest.mark.skipif(not CLONES, reason="set AURORA_CLONES; needs NOCA's Python packages in the uv cache")
def test_a_real_noca_worker_asks_is_approved_and_resumes():
    """Real NOCA agent and CLI, stub model: approve writes the file, deny does not."""
    path = run_out(os.path.join(HERE, "tools", "nocapath.py")).strip()
    r = subprocess.run([sys.executable, "-B", "-c", "import noca_agent.store"], capture_output=True,
                       env=dict(os.environ, PYTHONPATH=path))
    if r.returncode:
        pytest.skip("NOCA's packages are not on this machine")
    run(os.path.join(HERE, "tools", "noca_live.py"), HERE)

def run_out(*argv):
    return subprocess.run([sys.executable, "-B"] + list(argv), capture_output=True, text=True, check=True).stdout
