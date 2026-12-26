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

def tool(*args):
    return subprocess.run([sys.executable, "-B", os.path.join(ROOT, "tools", args[0]), *args[1:]], capture_output=True, text=True)

def test_analyze_finds_no_contradiction_and_the_saved_output_is_current():
    r = tool("analyze.py")
    assert r.returncode == 0 and "findings: 0; critical: 0" in r.stdout, r.stdout + r.stderr
    with open(os.path.join(ROOT, "spec", "analyze.txt")) as f:
        assert f.read() == r.stdout

def test_every_plant_against_analyze_is_caught():
    r = tool("plant.py")
    assert r.returncode == 0 and "total caught 1021 of 1021" in r.stdout, r.stdout + r.stderr

def test_the_generator_reproduces_the_specs(tmp_path):
    r = tool("gen.py", str(tmp_path / "s"))
    assert r.returncode == 0, r.stderr
    for base, _, files in os.walk(os.path.join(ROOT, "specs")):
        for name in files:
            if name == "design.md":      # written by tools/make_designs.py, held by test_designs.py
                continue
            here = os.path.join(base, name)
            made = tmp_path / "s" / os.path.relpath(here, os.path.join(ROOT, "specs"))
            with open(here) as f:
                assert made.read_text() == f.read(), here
