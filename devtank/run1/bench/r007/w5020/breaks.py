"""Loosen or remove every typed field, one at a time, on a temp copy; test_payloads.py must fail each time."""
import json, os, shutil, subprocess, sys, tempfile
master = sys.argv[1]
def suite(root):
    return subprocess.run([sys.executable, "-B", "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", "tests/test_payloads.py"],
                          cwd=root, capture_output=True, env={"PATH": os.environ["PATH"], "HOME": root}).returncode
with tempfile.TemporaryDirectory() as tmp:
    root = os.path.join(tmp, "m"); shutil.copytree(master, root)
    path = os.path.join(root, "aurora_contracts/data/payloads.json"); good = open(path).read()
    assert suite(root) == 0, "the unchanged copy must pass"
    breaks = []
    for ev, shapes in json.loads(good).items():
        for i, shape in enumerate(shapes):
            for f, t in shape.items():
                breaks.append((ev, i, "type", f)); breaks.append((ev, i, "drop" if f.endswith("?") else "optional", f))
    caught = 0; alive = []
    for ev, i, kind, f in breaks:
        p = json.loads(good); s = p[ev][i]
        if kind == "type": s[f] = "int" if s[f] != "int" else "str"
        elif kind == "drop": del s[f]
        else: s[f + "?"] = s.pop(f)
        open(path, "w").write(json.dumps(p))
        rc = suite(root)
        if rc == 1: caught += 1
        else: alive.append((ev, i, kind, f, rc))
    print("caught %d of %d planted payload breaks" % (caught, len(breaks))); print(*alive, sep="\n")
    sys.exit(bool(alive))
