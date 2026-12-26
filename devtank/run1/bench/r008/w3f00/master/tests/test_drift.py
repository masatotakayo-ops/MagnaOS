"""Drift checks against the pinned sources. Skipped on a checkout without them."""
import json, os, shutil, subprocess, sys
import pytest
from aurora_contracts import events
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
    with open(out) as a, open(os.path.join(HERE, "tools/mockup_defaults.json")) as b:
        assert a.read() == b.read()

@pytest.mark.skipif(not (CLONES and shutil.which("rustc")), reason="set AURORA_CLONES; needs rustc")
def test_no_accepted_path_escapes_under_agentds_own_resolve(tmp_path):
    src = subprocess.run([sys.executable, "-I", os.path.join(HERE, "tools", "cut_agentd_resolve.py"),
                          os.path.join(CLONES, "AgentVerse-OS")], capture_output=True, text=True, check=True).stdout
    (tmp_path / "r.rs").write_text(src)
    subprocess.run(["rustc", "--edition", "2021", "-o", str(tmp_path / "r"), str(tmp_path / "r.rs")], check=True, capture_output=True)
    out = subprocess.run([sys.executable, "-B", os.path.join(HERE, "tools", "probe_paths.py"), HERE, str(tmp_path / "r")],
                         capture_output=True, text=True, check=True).stdout
    assert " escapes 0 " in out and "names accepted: 0 " in out, out

def patched_mockup(tmp_path):
    """The specification's mockup with spec/mockup.patch applied (or as it is, once applied there)."""
    m = tmp_path / "mockup.html"
    shutil.copy(os.path.join(RUN, "bench/spec/mockup.html"), m)
    patch = os.path.join(HERE, "spec", "mockup.patch")
    def patching(*a):
        return subprocess.run(["patch", "--forward", "--batch", "--fuzz=0", "-i", patch, str(m), *a], capture_output=True, text=True)
    first = patching()
    # --forward skips hunks already applied, so a mockup that carries the patch passes too
    assert first.returncode == 0 or "previously applied" in first.stdout, first.stdout + first.stderr
    return str(m)

@pytest.mark.skipif(not (RUN and shutil.which("patch")), reason="set AURORA_RUN; needs patch")
def test_mockup_emits_still_match(tmp_path):
    out = subprocess.run([sys.executable, "-B", os.path.join(HERE, "tools", "mockup_emits.py"), patched_mockup(tmp_path)],
                         capture_output=True, text=True, check=True).stdout
    with open(os.path.join(HERE, "tests", "mockup_emits.json")) as f:
        assert json.loads(out) == json.load(f)

@pytest.mark.skipif(not (RUN and shutil.which("patch") and _playwright()), reason="set AURORA_RUN; needs node, playwright, patch")
def test_every_event_the_running_mockup_sends_is_accepted(tmp_path):
    out = str(tmp_path / "events.json")
    r = subprocess.run(["node", os.path.join(HERE, "tools", "capture_events.js"), patched_mockup(tmp_path), out],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    with open(out) as f:
        seen = json.load(f)
    for e in seen:
        events.check_payload(e["type"], e["data"])
    assert len(seen) >= 20

@pytest.mark.skipif(not RUN, reason="set AURORA_RUN")
def test_reuse_candidates_still_match_the_search_cache():
    run(os.path.join(HERE, "tools", "candidates.py"), RUN, "--check")
