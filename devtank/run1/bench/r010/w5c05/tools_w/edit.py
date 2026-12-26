#!/usr/bin/env python3
"""python3 -I edit.py MASTER  : the one replaced block in tools/reuse_decision.py, and the one test it changes."""
import sys, pathlib, re
M = pathlib.Path(sys.argv[1])
p = M / "tools/reuse_decision.py"
s = p.read_text()
def swap(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)

a = s.index('DECIDE = {"no"'); b = s.index("def rows(matrix):")
s = s[:a] + '''def decide(i, c, verdict):
    """A first candidate that only partly fits gets the written decision, never an open one. Every other
    candidate that was read gets its own, and leaves the unread list."""
    d = json.loads((ROOT / "spec/decisions.json").read_text()).get(i, {})
    first, c["read"] = d.get("first"), d.get("also", [])
    if first and first["repo"] != c["repo"]:
        sys.exit(i + ": the decision is about another candidate")
    if verdict != "no" and not first:
        sys.exit(i + ": partial fit with no decision")
    c["decision"] = "%s. %s" % (first["verdict"], first["reason"]) if first else "Rejected."
    if first:
        c["commit"], c["evidence"] = first["commit"], first["evidence"]
    seen = [x["repo"] for x in c["read"]]
    if [x for x in seen if x not in c["unread"]]:
        sys.exit(i + ": read a repository the search did not leave unread")
    c["unread"] = [x for x in c["unread"] if x not in seen]
    return c

def at(repo, e):
    return "`spec/reuse_ev/%s/%s:%d`" % (repo.replace("/", "__"), e["file"], e["line"])

''' + s[b:]
swap('return {"repo": full,', 'return decide(i, {"repo": full,')
swap('"decision": DECIDE[verdict], "reason": reason,', '"reason": reason,')
swap('r["full_name"] != full]}', 'r["full_name"] != full]}, verdict)')
a = s.index("def block(i, c):"); b = s.index("def errors(i, plan, c):")
s = s[:a] + '''def block(i, c):
    other = c["unread"]
    out = [HEAD, "",
        "- **Candidate**: `%s`" % c["repo"],
        "- **Licence**: %s, read in `%s`" % (c["licence"], c["licence_file"]),
        "- **Decision**: %s" % c["decision"]]
    if "evidence" in c:
        out.append("- **Seen at** commit `%s`: %s" % (c["commit"][:10], at(c["repo"], c["evidence"])))
    out.append("- **Reason** (from the gap matrix, not run here): %s" % c["reason"])
    for x in c["read"]:
        out.append("- **Also read** (not run here): `%s` (%s, commit `%s`, %s): %s. %s. %s" % (
            x["repo"], x["licence"], x["commit"][:10], at(x["repo"], x["evidence"]), x["delivers"], x["verdict"], x["reason"]))
    out += ["- **Search record**: `bench/reuse/%s.json`" % i,
        "- **Permissive results not read**: %d" % len(other) + (": " + ", ".join("`%s`" % x for x in other) if other else "")]
    return "\\n".join(out) + "\\n"

''' + s[b:]
p.write_text(s)
t = M / "tests/test_specs.py"
u = t.read_text()
old = '''plan.write_text(plan.read_text().replace("**Decision**: Not adopted.", "**Decision**: Adopted."))'''
assert u.count(old) == 1
t.write_text(u.replace(old, '''assert "**Decision**: Adopt." in plan.read_text()
    plan.write_text(plan.read_text().replace("**Decision**: Adopt.", "**Decision**: Rejected."))'''))
