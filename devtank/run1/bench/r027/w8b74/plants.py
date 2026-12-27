"""python3 -B plants.py : after the merge, plant again every break of E0136, E0137, and E0141 (and the three this
fold added) on a copy of master/; its unit test file must go red. No Docker."""
import ast, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); R26 = os.path.join(HERE, "..", "..", "r026")
def table(path):          # the PLANTS literal of an earlier entry, read and never run
    for n in ast.parse(open(path).read()).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PLANTS":
            return ast.literal_eval(n.value)
ALL = [(n, "aurora_slice/admin.py", a, b, "tests/test_admin.py") for n, (a, b) in table(R26 + "/w9121/plants.py").items()]
ALL += [(n, "aurora_slice/places.py", a, b, "tests/test_places.py") for n, a, b in table(R26 + "/w7206/plants.py")]
ALL += [(n, p, a, b, "tests/test_setup.py") for n, p, a, b in table(R26 + "/w25b9/plants.py")]
ALL += [("admin compares Keycloak numbers", "aurora_slice/admin.py", 'id=names.get(u["id"], u["id"])', 'id=u["id"]', "tests/test_admin.py"),
        ("role change sent under the chosen name", "aurora_slice/admin.py", 'self.kc.set_role(u["sub"]', 'self.kc.set_role(x["user"]', "tests/test_admin.py")]
blind = 0
for name, path, old, new, test in ALL:
    with tempfile.TemporaryDirectory() as t:
        d = os.path.join(t, "m")
        shutil.copytree(os.path.join(HERE, "master"), d, ignore=shutil.ignore_patterns("__pycache__", ".env"))
        s = open(os.path.join(d, path)).read()
        if old not in s:
            print("MISSING", name); blind += 1; continue
        open(os.path.join(d, path), "w").write(s.replace(old, new, 1))
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", test], cwd=d,
                           capture_output=True, text=True, timeout=250)
        blind += r.returncode != 1
        print("%-5s %-40s %s" % ("RED" if r.returncode == 1 else "GREEN", name, r.stdout.strip().splitlines()[-1]), flush=True)
print("plants: %d, not red: %d" % (len(ALL), blind))
