"""Route table of AgentVerse cloudd from the pinned source. Usage: extract_routes.py CLONES [--check]
(E0042's reader: E0038's missed 8 routes and wrote 2 with a doubled /api.)"""
import json, os, re, subprocess, sys
repo = os.path.join(sys.argv[1], "AgentVerse-OS")
src = open(repo + "/cloudd/src/api.rs").read().split("pub fn router(")[1].split('.nest("/api", api)')[0]
rows = []
for chunk in re.split(r"\.route\(", src)[1:]:
    path = re.match(r'\s*"([^"]+)"', chunk).group(1)
    rows.append(["/api" + path, sorted({m.upper() for m in re.findall(r"\b(get|post|put|delete|patch)\(", chunk.split("\n")[0])})])
commit = subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()
text = json.dumps({"commit": commit, "file": "cloudd/src/api.rs", "routes": rows}, indent=0) 
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tests", "cloudd_routes.json")
if "--check" in sys.argv:
    sys.exit(0 if json.load(open(out)) == json.loads(text) else "cloudd routes DRIFTED")
open(out, "w").write(text); print(len(rows), "routes")
