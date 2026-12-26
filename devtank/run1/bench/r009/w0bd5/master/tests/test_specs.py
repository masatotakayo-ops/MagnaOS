"""L3: every feature has its three Spec Kit files and each plan names contracts that exist."""
import json, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def l3(specs):
    return subprocess.run([sys.executable, "-B", os.path.join(ROOT, "tools", "l3check.py"), str(specs),
                           "--matrix", os.path.join(ROOT, "spec", "matrix.md"), "--package", ROOT],
                          capture_output=True, text=True)

def test_all_55_features_are_clean():
    r = l3(os.path.join(ROOT, "specs"))
    assert r.returncode == 0 and "L3 features clean: 55/55; errors: 0" in r.stdout, r.stdout + r.stderr

def test_a_missing_row_plan_without_its_candidate_fails(tmp_path):
    with open(os.path.join(ROOT, "spec", "candidates.json")) as f:
        missing = json.load(f)
    assert len(missing) == 15
    shutil.copytree(os.path.join(ROOT, "specs"), tmp_path / "s")
    for feature in missing:
        plan = tmp_path / "s" / feature / "plan.md"
        plan.write_text("\n".join(x for x in plan.read_text().splitlines() if not x.startswith("- **Decision**")))
    r = l3(tmp_path / "s")
    assert r.returncode == 1 and "L3 features clean: 40/55" in r.stdout, r.stdout

def test_a_plan_that_claims_an_open_adoption_as_made_fails(tmp_path):
    shutil.copytree(os.path.join(ROOT, "specs"), tmp_path / "s")
    plan = tmp_path / "s" / "inbox" / "plan.md"
    plan.write_text(plan.read_text().replace("**Decision**: Not adopted.", "**Decision**: Adopted."))
    assert l3(tmp_path / "s").returncode == 1
