import json, sys, pathlib
k = sys.argv[1]
def edit(name, f):
    p = pathlib.Path("spec") / name
    d = json.loads(p.read_text()); f(d); p.write_text(json.dumps(d))
if k == "decision": edit("candidates.json", lambda d: d["inbox"].update(decision="Adopting that part is still open."))
if k == "line": edit("decisions.json", lambda d: d["opcap"]["also"][0]["evidence"].update(line=2))
if k == "licence": edit("decisions.json", lambda d: d["events"]["also"][0].update(licence="Apache-2.0"))
if k == "drop": edit("candidates.json", lambda d: d["settings"]["read"].pop())
