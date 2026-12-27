"""Planted breaks: each must turn tests/test_comms.py red. Run from this folder: python3 -B plants.py"""
import os, shutil, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
PLANTS = [
 ("a reply leaves without a hold", "aurora_slice/comms.py", '        return _hold(app, p, "Send this reply', '        app.mail_out.append(args)\n        return _hold(app, p, "Send this reply'),
 ("a Viewer may change things", "aurora_slice/comms.py", 'perm.check(p, "write", desktop, data_class="internal")     # a Viewer', 'perm.check(p, "read", desktop, data_class="internal")     # a Viewer'),
 ("a person of another desktop may read", "aurora_slice/comms.py", '    perm.check(p, "read", desktop, data_class="internal")\n    with', '    with'),
 ("a changed file is still deleted", "aurora_slice/comms.py", ' or _digest(full) != spec["was"]', ''),
 ("a yes does nothing", "aurora_slice/core.py", '                comms.release(self, x)', '                pass'),
 ("the path check is skipped", "aurora_slice/comms.py", 'full = safe_path(root, rel) if rel else os.path.realpath(root)', 'full = os.path.join(root, rel)'),
]
red = 0
for name, f, old, new in PLANTS:
    with tempfile.TemporaryDirectory() as t:
        shutil.copytree(os.path.join(HERE, "master"), t + "/m")
        p = os.path.join(t, "m", f)
        with open(p) as h:
            s = h.read()
        assert s.count(old) == 1, name
        s = s.replace(old, new)
        if name == "the path check is skipped":        # both checks off: the adapter's and the stand-in's
            s = s.replace('    ops = AgentVerse.ops + (', '    def validate(self, op, args):\n        pass\n\n    ops = AgentVerse.ops + (')
        with open(p, "w") as h:
            h.write(s)
        r = subprocess.run(["python3", "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_comms.py"],
                           cwd=t + "/m", capture_output=True, text=True)
        red += r.returncode != 0
        print("%s  %s: %s" % ("RED " if r.returncode else "GREEN", name, r.stdout.strip().splitlines()[-1]))
print("%d of %d planted breaks turn red" % (red, len(PLANTS)))
