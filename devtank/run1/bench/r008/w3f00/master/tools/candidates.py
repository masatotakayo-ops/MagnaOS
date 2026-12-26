"""spec/candidates.json: the reuse-first project of each missing row, its licence, the verdict, the
reason, and the permissive search results nobody read. Verdict and reason come from the matrix note.
The candidate is the clone in bench/reuse; the licence must agree with the search cache AND with the
clone's own licence file. Exits when a source cannot be found. Does NOT test that a reason is true.
Usage: candidates.py RUN_FOLDER [--check]      (E0037 over E0038)"""
import json, os, re, sys
from pathlib import Path
run = Path(sys.argv[1]); root = Path(__file__).resolve().parents[1]
SIGN = {"MIT": "MIT License", "Apache-2.0": "Apache License", "BSD-3-Clause": "Neither the name"}
out = {}
for line in open(root / "spec/matrix.md"):
    c = [x.strip() for x in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
    if len(c) != 6 or c[1] != "missing":
        continue
    i = c[0]
    m = re.search(r"Reuse-first: (\S+) \(([^)]+)\), ((partial|no|test aid only)\b.*?)(?=\s*\[lic:|$)", c[5])
    if not m:
        sys.exit("%s: matrix note has no readable Reuse-first sentence" % i)
    name, lic, reason, verdict = m.groups()
    d = json.loads((run / "bench/reuse" / (i + ".json")).read_text())
    if not d["clones"]:
        sys.exit("%s: cache has no cloned candidate" % i)
    full = d["clones"][0].split("/repos/")[1].replace("__", "/", 1)
    hit = [r for r in d["results"] if r["full_name"] == full]
    if not hit or full.split("/")[1] != name:
        sys.exit("%s: matrix names %s, cache cloned %s" % (i, name, full))
    repo = run / "bench/reuse/repos" / full.replace("/", "__")
    files = sorted(p for p in repo.iterdir() if p.name.upper().startswith(("LICENSE", "COPYING")))
    if not files or hit[0]["license"] != lic or SIGN[lic] not in files[0].read_text():
        sys.exit("%s: licence %s not borne out by cache and licence file" % (i, lic))
    out[i] = {"repo": full, "licence": lic, "licence_file": files[0].relative_to(run).as_posix(),
              "verdict": verdict, "reason": reason,
              "unread": [r["full_name"] for r in d["results"] if not r.get("excluded") and r["full_name"] != full]}
text = json.dumps(out, indent=1, sort_keys=True) + "\n"; path = root / "spec/candidates.json"
if "--check" in sys.argv:
    sys.exit(0 if path.read_text() == text else "candidates DRIFTED")
path.write_text(text)
rows = [v for v in out.values()]
print("candidates %d; rows with unread permissive results %d; unread results %d" %
      (len(rows), sum(bool(v["unread"]) for v in rows), sum(len(v["unread"]) for v in rows)))
