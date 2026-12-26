#!/usr/bin/env python3
"""Reuse decision block for plans of matrix rows marked missing (patches model entry E0032).
Candidate = the clone in bench/reuse/<id>.json; licence = the cache AND the clone's licence file;
decision and reason = the 'Reuse-first:' sentence of the gap matrix row. Exits if a source cannot be found.
Tests agreement with sources. Does NOT test that the reason is true of the project.
Usage (from run1): python3 bench/r007/wfab7/reuse_decision.py <specs_dir> <matrix.md>   (rewrites plan.md)"""
import json, re, sys, pathlib
RUN = pathlib.Path(__file__).resolve().parents[3]
CACHE = RUN / "bench/reuse"
HEAD = "## Reuse-first decision"
SIGN = {"MIT": "MIT License", "Apache-2.0": "Apache License", "BSD-3-Clause": "Neither the name"}
DECIDE = {"no": "Rejected.", "partial": "Not adopted. It fits part of the feature only, and adopting that part is still open.",
          "test aid only": "Not adopted. It is a test aid only, and adopting it for tests is still open."}

def rows(matrix):
    out = {}
    for line in open(matrix):
        c = [x.strip() for x in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if len(c) == 6: out[c[0]] = (c[1], c[5])
    return out

def reuse_block(i, note):
    d = json.loads((CACHE / f"{i}.json").read_text())
    m = re.search(r"Reuse-first: (\S+) \(([^)]+)\), ((partial|no|test aid only)\b.*?)(?=\s*\[lic:|$)", note)
    if not m: sys.exit(f"{i}: matrix note has no readable Reuse-first sentence")
    name, lic, reason, verdict = m.groups()
    if not d["clones"]: sys.exit(f"{i}: cache has no cloned candidate")
    full = d["clones"][0].split("/repos/")[1].replace("__", "/", 1)
    hit = [r for r in d["results"] if r["full_name"] == full]
    if not hit or full.split("/")[1] != name: sys.exit(f"{i}: matrix names {name}, cache cloned {full}")
    repo = CACHE / "repos" / full.replace("/", "__")
    files = sorted(p for p in repo.iterdir() if p.name.upper().startswith(("LICENSE", "COPYING")))
    if not files or hit[0]["license"] != lic or SIGN[lic] not in files[0].read_text():
        sys.exit(f"{i}: licence {lic} not borne out by cache and licence file")
    other = [r["full_name"] for r in d["results"] if not r.get("excluded") and r["full_name"] != full]
    lines = [HEAD, "",
        f"- **Candidate**: `{full}`",
        f"- **Licence**: {lic}, read in `bench/reuse/repos/{repo.name}/{files[0].name}`",
        f"- **Decision**: {DECIDE[verdict]}",
        f"- **Reason** (from the gap matrix, not run here): {reason}",
        f"- **Search record**: `bench/reuse/{i}.json`",
        f"- **Permissive results not read**: {len(other)}" + (": " + ", ".join(f"`{x}`" for x in other) if other else "")]
    return "\n".join(lines) + "\n"

def reuse_errors(i, plan, note):
    """Each line of the block must be in the plan, verbatim, inside its section."""
    sec = re.search(rf"^{HEAD}\n.*?(?=^## |\Z)", plan, re.M | re.S)
    have = sec.group(0).splitlines() if sec else []
    e = [f"plan.md reuse decision lacks or changes: {l[:40]}" for l in reuse_block(i, note).splitlines() if l and l not in have]
    if "ev/reuse/" in plan: e.append("plan.md cites the broken path ev/reuse")
    return e

def apply(i, plan, note):
    plan = plan.replace("`ev/reuse/", "`bench/reuse/")
    plan = re.sub(rf"^{HEAD}\n.*?(?=^## |\Z)", "", plan, flags=re.M | re.S)
    return plan.replace("## Constitution Check", reuse_block(i, note) + "\n## Constitution Check", 1)

if __name__ == "__main__":
    specs = pathlib.Path(sys.argv[1]); done = []
    for i, (status, note) in rows(sys.argv[2]).items():
        if status == "missing":
            p = specs / i / "plan.md"; p.write_text(apply(i, p.read_text(), note)); done.append(i)
    print(f"wrote decision into {len(done)} plans:", " ".join(done))
