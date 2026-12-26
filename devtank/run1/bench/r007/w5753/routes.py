import json, re, subprocess, sys
repo = sys.argv[1]
src = open(repo + "/cloudd/src/api.rs").read().split("pub fn router(")[1].split('.nest("/api", api)')[0]
rows = []
for i, chunk in enumerate(re.split(r"\.route\(", src)[1:]):
    path = re.match(r'\s*"([^"]+)"', chunk).group(1)
    head = chunk.split("\n")[0]
    methods = sorted({m.upper() for m in re.findall(r"\b(get|post|put|delete|patch)\(", head)})
    rows.append(["/api" + path, methods])
commit = subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()
json.dump({"commit": commit, "file": "cloudd/src/api.rs", "routes": rows}, sys.stdout, indent=0)
