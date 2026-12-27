"""python3 -B plants.py <name>: copy the tree, plant one break, run the browser check, print what turned red."""
import os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
PLANTS = {
    "word":   ("aurora_slice/arabic.js", "'Spend by job':'الإنفاق حسب المهمة',", ""),
    "rights": ("aurora_slice/board.py", 'perm.may_approve(person, d["owner"], d["effect"], d["desktop"]))', 'True)'),
    "font":   ("aurora_slice/brand.py", "faces.append(_face(family, weight, name, ARABIC))", "pass"),
    "wrap":   ("aurora_slice/bridge.js", '<b style="overflow-wrap:anywhere">${title(d.title)}</b>', '<b>${title(d.title)}</b>'),
    "layout": ("aurora_slice/brand.py", "html[dir=rtl] .wb .tt .fvr{margin-left:0;margin-right:auto}",
               "html[dir=rtl] .wb .tt .fvr{margin-left:600px}"),
}
name = sys.argv[1]
path, old, new = PLANTS[name]
with tempfile.TemporaryDirectory() as t:
    tree = os.path.join(t, "m")
    shutil.copytree(os.path.join(HERE, "master"), tree)
    s = open(os.path.join(tree, path), encoding="utf-8").read()
    assert s.count(old) == 1, (name, s.count(old))
    open(os.path.join(tree, path), "w", encoding="utf-8").write(s.replace(old, new))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "local.py"), tree, os.path.join(HERE, "arabic_check.js")],
                       capture_output=True, text=True, timeout=270, env=dict(os.environ, QUICK="1"))
    red = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
    print("PLANT", name, "->", len(red), "red, exit", r.returncode)
    print("\n".join(l[:230] for l in red))
