import json, re, pathlib
M = pathlib.Path("master")
(M/"tools/reuse_decision.py").write_text('''#!/usr/bin/env python3
"""Reuse-first decision of every missing row (E0037, merged with E0038's candidates.json).
  reuse_decision.py RUN_FOLDER [--check]   rebuild spec/candidates.json from bench/reuse and the matrix
  reuse_decision.py --plans                write the section into specs/<id>/plan.md
The section says what the matrix decided. It does not prove the reason is true of the project."""
import json, re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
HEAD = "## Reuse-first decision"
SIGN = {"MIT": "MIT License", "Apache-2.0": "Apache License", "BSD-3-Clause": "Neither the name"}
DECIDE = {"no": "Rejected.", "partial": "Not adopted. It fits part of the feature only, and adopting that part is still open.",
          "test aid only": "Not adopted. It is a test aid only, and adopting it for tests is still open."}

def rows(matrix):
    out = {}
    for line in open(matrix):
        c = [x.strip() for x in re.split(r"(?<!\\\\)\\|", line.strip())[1:-1]]
        if len(c) == 6:
            out[c[0]] = (c[1], c[5])
    return out

def facts(run, i, note):
    d = json.loads((run / "bench/reuse" / (i + ".json")).read_text())
    m = re.search(r"Reuse-first: (\\S+) \\(([^)]+)\\), ((partial|no|test aid only)\\b.*?)(?=\\s*\\[lic:|$)", note)
    if not m:
        sys.exit(i + ": matrix note has no readable Reuse-first sentence")
    name, lic, reason, verdict = m.groups()
    full = d["clones"][0].split("/repos/")[1].replace("__", "/", 1)
    hit = [r for r in d["results"] if r["full_name"] == full]
    repo = run / "bench/reuse/repos" / full.replace("/", "__")
    files = sorted(p for p in repo.iterdir() if p.name.upper().startswith(("LICENSE", "COPYING")))
    if not hit or full.split("/")[1] != name or not files or hit[0]["license"] != lic or SIGN[lic] not in files[0].read_text():
        sys.exit("%s: candidate %s or licence %s not borne out" % (i, name, lic))
    return {"repo": full, "licence": lic, "licence_file": "bench/reuse/repos/%s/%s" % (repo.name, files[0].name),
            "decision": DECIDE[verdict], "reason": reason,
            "unread": [r["full_name"] for r in d["results"] if not r.get("excluded") and r["full_name"] != full]}

def block(i, c):
    other = c["unread"]
    return "\\n".join([HEAD, "",
        "- **Candidate**: `%s`" % c["repo"],
        "- **Licence**: %s, read in `%s`" % (c["licence"], c["licence_file"]),
        "- **Decision**: %s" % c["decision"],
        "- **Reason** (from the gap matrix, not run here): %s" % c["reason"],
        "- **Search record**: `bench/reuse/%s.json`" % i,
        "- **Permissive results not read**: %d" % len(other) + (": " + ", ".join("`%s`" % x for x in other) if other else "")]) + "\\n"

def errors(i, plan, c):
    sec = re.search("^" + HEAD + "\\n.*?(?=^## |\\\\Z)", plan, re.M | re.S)
    have = sec.group(0).splitlines() if sec else []
    return [l for l in block(i, c).splitlines() if l and l not in have]

def apply(i, plan, c):
    plan = plan.replace("`ev/reuse/", "`bench/reuse/")
    plan = re.sub("^\\\\*\\\\*Reuse-first candidate\\\\*\\\\*.*\\n\\n?", "", plan, flags=re.M)
    plan = re.sub("^" + HEAD + "\\n.*?(?=^## |\\\\Z)", "", plan, flags=re.M | re.S)
    return plan.replace("## Constitution Check", block(i, c) + "\\n## Constitution Check", 1)

if __name__ == "__main__":
    store = ROOT / "spec/candidates.json"
    if sys.argv[1] == "--plans":
        for i, c in json.loads(store.read_text()).items():
            p = ROOT / "specs" / i / "plan.md"
            p.write_text(apply(i, p.read_text(), c))
    else:
        run = pathlib.Path(sys.argv[1])
        new = {i: facts(run, i, n) for i, (s, n) in rows(ROOT / "spec/matrix.md").items() if s == "missing"}
        text = json.dumps(new, indent=1, sort_keys=True) + "\\n"
        if "--check" in sys.argv:
            sys.exit(0 if store.read_text() == text else 1)
        store.write_text(text)
''')
p=M/"tools/l3check.py"; s=p.read_text()
a=s.index('                c = cand.get(i, {})'); b=s.index('            if status.get(i) in ("partial", "missing") and')
s=s[:a]+'''                c = cand.get(i)
                if not c or reuse.errors(i, pl, c) or "ev/reuse/" in pl:
                    e.append("missing row: plan lacks its reuse-first candidate, licence, and reason")
'''+s[b:]
s=s.replace('import json, re, sys, pathlib, importlib.util\n','import json, re, sys, pathlib\nsys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))\nimport reuse_decision as reuse\n')
p.write_text(s)
p=M/"tests/test_specs.py"; s=p.read_text()
s=s.replace('''        plan.write_text("\\n".join(x for x in plan.read_text().splitlines() if not x.startswith("**Reuse-first")))''','''        plan.write_text("\\n".join(x for x in plan.read_text().splitlines() if not x.startswith("- **Decision**")))''')
s+='''
def test_a_plan_that_claims_an_open_adoption_as_made_fails(tmp_path):
    shutil.copytree(os.path.join(ROOT, "specs"), tmp_path / "s")
    plan = tmp_path / "s" / "inbox" / "plan.md"
    plan.write_text(plan.read_text().replace("**Decision**: Not adopted.", "**Decision**: Adopted."))
    assert l3(tmp_path / "s").returncode == 1
'''
p.write_text(s)
p=M/"breaks.py"; s=p.read_text(); s=s.replace("""'e.append("missing row: plan lacks its reuse-first candidate, licence, and reason")'""", """'e.append("missing row: plan lacks its reuse-first candidate, licence, and reason")'""")
(M/"tools/candidates.py").unlink()
p=M/"tests/test_drift.py"; p.write_text(p.read_text()+'''
@pytest.mark.skipif(not RUN, reason="set AURORA_RUN")
def test_reuse_decisions_still_match_the_search_records():
    run(os.path.join(HERE, "tools", "reuse_decision.py"), RUN, "--check")
''')
