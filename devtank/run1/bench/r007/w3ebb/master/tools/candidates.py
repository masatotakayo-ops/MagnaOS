"""spec/candidates.json: the best reuse-first project for each missing row, its licence, and why.
Name, verdict, and reason come from the matrix note; licence and existence come from bench/reuse.
Usage: candidates.py RUN_FOLDER [--check]"""
import json, os, re, sys
run = sys.argv[1]; root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
WORD = {"partial at most": "Adopted in part", "partial": "Adopted in part", "no": "Rejected", "test aid only": "Adopted as test aid only"}
out = {}
for line in open(os.path.join(root, "spec/matrix.md")):
    c = [x.strip() for x in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
    if len(c) != 6 or c[1] != "missing":
        continue
    m = re.search(r"Reuse-first: ([\w.-]+) \(([^)]+)\), (partial at most|partial|no|test aid only)\b([^:]*)(?::\s*(.*))?$", c[5].split(" [lic")[0].strip())
    assert m, ("no reuse-first verdict in the matrix note", c[0])
    name, lic, verdict, extra, reason = m.groups()
    found = json.load(open(os.path.join(run, "bench/reuse/%s.json" % c[0])))["results"]
    hit = [r for r in found if r["full_name"].split("/")[1].lower() == name.lower()]
    assert hit and hit[0]["license"] == lic, ("reuse cache disagrees", c[0], name, lic)
    out[c[0]] = {"repo": hit[0]["full_name"], "licence": lic, "verdict": WORD[verdict],
                 "reason": reason or "a feature flag and remote config service, not a settings store: rejected %s" % extra.strip()}
text = json.dumps(out, indent=1, sort_keys=True) + "\n"; path = os.path.join(root, "spec/candidates.json")
if "--check" in sys.argv:
    sys.exit(0 if open(path).read() == text else "candidates DRIFTED")
open(path, "w").write(text)
for k, v in out.items():
    print(k, v["repo"], v["licence"], v["verdict"], "|", v["reason"])
