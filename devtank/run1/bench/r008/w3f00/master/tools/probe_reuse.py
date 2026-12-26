"""Tamper every missing-row reuse block of a master and count what its l3check catches. usage: probe_reuse.py MASTER"""
import json, os, re, shutil, subprocess, sys, tempfile
M = os.path.abspath(sys.argv[1]); miss = list(json.load(open(M + "/spec/candidates.json")))
def clean(specs):
    r = subprocess.run([sys.executable, "-B", M + "/tools/l3check.py", specs, "--matrix", M + "/spec/matrix.md",
                        "--package", M], capture_output=True, text=True)
    return r.returncode == 0
def block(plan):
    m = re.search(r"^## Reuse-first decision\n.*?(?=^## )|^\*\*Reuse-first candidate\*\*[^\n]*\n", plan, re.M | re.S)
    return m.group(0)
with tempfile.TemporaryDirectory() as tmp:
    s = tmp + "/s"; shutil.copytree(M + "/specs", s); assert clean(s), "unplanted copy must pass"
    n = {"removed": [0, 0], "reversed": [0, 0]}
    def plant(p, orig, new, kind):
        assert new != orig
        open(p, "w").write(new); n[kind][0] += not clean(s); n[kind][1] += 1; open(p, "w").write(orig)
    for i in miss:
        p = s + "/" + i + "/plan.md"; t = open(p).read(); b = block(t)
        for l in [x for x in b.splitlines() if x.strip() and not x.startswith("## ")]:
            plant(p, t, t.replace(l + "\n", "", 1), "removed")
        # reverse the reason, keeping its opening words so a prefix check still sees them
        line = next(x for x in b.splitlines() if x.startswith(("**Reuse-first candidate**", "- **Reason**")))
        plant(p, t, t.replace(line, line + " In fact the opposite is true and it was adopted whole.", 1), "reversed")
    for k, (c, total) in n.items():
        print("%s: %d of %d caught" % (k, c, total))
    print("broken ev/reuse paths in plans: %d" % sum("ev/reuse/" in open(M + "/specs/%s/plan.md" % i).read() for i in miss))
