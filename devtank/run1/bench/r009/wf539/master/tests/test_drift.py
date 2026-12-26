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
    values = {"task_id": "t1", "query": "-x open mail", "mode": "sequential", "after": 0, "answer": "-x v2",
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

@pytest.mark.skipif(not (CLONES and os.environ.get("NOCA_PY")), reason="set AURORA_CLONES and NOCA_PY (a Python with NOCA's requirements)")
def test_real_noca_worker_is_held_and_approval_resumes(monkeypatch):
    """The real CLI, orchestrator, and store; stand-in model and desktop services. About one minute."""
    monkeypatch.setenv("NOCA_SRC", os.path.join(CLONES, "NOCA", "agent", "src"))
    monkeypatch.syspath_prepend(os.path.join(HERE, "tools"))
    from noca_standin import Worker
    from aurora_contracts import events, permissions as perm
    from aurora_contracts.adapters import Noca
    from aurora_contracts.gate import Gate
    from aurora_contracts.job import Job
    ledger = events.Ledger(*events.hmac_keys())
    owner = perm.Principal("olga", "Owner", clearance="restricted")
    w = Worker(steps=("a", "b"))
    try:
        w({"argv": ["noca-agent", "run", "--task-id=t1", "--query=do", "--mode=sequential"]})
        ad = Noca(w, Gate(), ledger)
        job = Job("WO-1", owner.id, "plant", "line2", ("agent:noca",), ("noca",), 1.0, 40, ledger=ledger)
        ad.follow("t1", job, owner)
        for command in ("echo a", "echo b"):
            ran = w.calls.count("/command/execute")
            ad.poll("t1")
            (item,) = ad.open
            assert job.state == "held" and command in ad.open[item]["body"]
            assert w.calls.count("/command/execute") == ran          # nothing ran while held
            ad.decide(item, owner, "approve")
            assert w.calls.count("/command/execute") == ran + 1      # approval resumed the worker
        assert ad.poll("t1") == "succeeded" and job.state == "verifying"
    finally:
        w.close()
