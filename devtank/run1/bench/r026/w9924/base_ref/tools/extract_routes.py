"""Route table of AgentVerse cloudd from the pinned source. Usage: extract_routes.py CLONES [--check]"""
import json, os, re, sys
src = open(os.path.join(sys.argv[1], "AgentVerse-OS/cloudd/src/api.rs")).read()
routes = {}
for path, verbs in re.findall(r'\.route\(\s*"([^"]+)",\s*((?:(?:get|post|put|patch|delete)\(\w+\)\.?)+)', src):
    routes["/api" + path] = sorted(v.upper() for v in re.findall(r"(get|post|put|patch|delete)\(", verbs))
text = json.dumps(routes, indent=1, sort_keys=True) + "\n"
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tests", "cloudd_routes.json")
if "--check" in sys.argv:
    sys.exit(0 if open(out).read() == text else "cloudd routes DRIFTED")
open(out, "w").write(text); print(len(routes), "routes")
