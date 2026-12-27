"""One break per clause of the screen law, each on a copy; tests/test_screens.py must go red for it,
then pass on the unbroken tree. python3 -B plants.py"""
import os, shutil, subprocess, sys, tempfile
TREE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tree")
F = "aurora_slice/screens.py"
PLANTS = {
    "sample row from a source that is off": ('    rows += [{"id": str(e["id"])', '    rows.append({"id": "s1", "source": "outlook", "title": "Sample", "text": ""})\n    rows += [{"id": str(e["id"])'),
    "off source without a reason": ('"off", "No %s connector is built." % kind', '"off", ""'),
    "Inbox keeps its own copy of holds": ('for i, d in app.board.decide.items()]', 'for i, d in app.__dict__.setdefault("_kept", dict(app.board.decide)).items()]'),
    "a read writes to the Ledger": ('    return dict(extra, screen=name', '    app.ledger.emit("admin.action", "aurora", desktop, data={"cat": "screen", "act": "read", "obj": name})\n    return dict(extra, screen=name'),
    "Files skips the path rule": ('            full = safe_path(root, rel)          #', '            full = os.path.join(root, rel)          #'),
    "Files takes any asked path": ('here = safe_path(root, path) if path else', 'here = os.path.join(root, path) if path else'),
}
def run(tree):
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_screens.py"],
                       cwd=tree, capture_output=True, text=True, timeout=200)
    return r.returncode, r.stdout.strip().splitlines()[-1]
caught = 0
for name, (a, b) in PLANTS.items():
    d = os.path.join(tempfile.mkdtemp(), "t"); shutil.copytree(TREE, d)
    p = os.path.join(d, F); s = open(p).read(); assert s.count(a) == 1, name
    open(p, "w").write(s.replace(a, b))
    code, last = run(d); caught += code != 0
    print("%-5s %s: %s" % ("RED" if code else "MISSED", name, last)); shutil.rmtree(os.path.dirname(d))
code, last = run(TREE)
print("unbroken: exit %d, %s" % (code, last)); print("%d of %d plants caught" % (caught, len(PLANTS)))
sys.exit(not (caught == len(PLANTS) and code == 0))
