"""sh: python3 -B breaks.py MASTER ARCH. Each planted break, on a copy, must make standins.py exit non-zero."""
import json, pathlib, shutil, subprocess, sys, tempfile
here = pathlib.Path(__file__).resolve().parent
master, arch = sys.argv[1], sys.argv[2]

def edit(path, old, new):
    text = path.read_text()
    assert old in text, (path, old)
    path.write_text(text.replace(old, new, 1))

def reg(t, f):
    p = t / "r.json"; d = json.loads(p.read_text()); f(d); p.write_text(json.dumps(d))

def drop(i): return lambda t: reg(t, lambda d: d.__setitem__("rows", [r for r in d["rows"] if r["id"] != i]))

PLANTS = {
 "row deleted (buzz)": drop("buzz"),
 "required row deleted (cloud-model)": drop("cloud-model"),
 "register emptied": lambda t: reg(t, lambda d: d.__setitem__("rows", [])),
 "new Mock class, unlisted": lambda t: (t / "m/aurora_slice/mail.py").write_text((t / "m/aurora_slice/mail.py").read_text() + "\nclass MockSms:\n    pass\n"),
 "new MOCKED line, unlisted": lambda t: edit(t / "m/aurora_slice/mocks.py", "MOCKED = (", 'MOCKED = ("meeting server (none)",\n          '),
 "slice code gone": lambda t: shutil.rmtree(t / "m/aurora_slice"),
 "adapter renamed": lambda t: edit(t / "m/aurora_contracts/adapters/buzz.py", "class Buzz(", "class Buzz2("),
 "replacement check blank": lambda t: reg(t, lambda d: d["rows"][0]["replace"].__setitem__("check", " ")),
 "component dropped from register": lambda t: reg(t, lambda d: d["not_connected"].pop("LiveKit")),
}

def run(plant):
    with tempfile.TemporaryDirectory() as d:
        t = pathlib.Path(d)
        shutil.copytree(master, t / "m", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(here / "deploy/standins.json", t / "r.json")
        if plant: plant(t)
        r = subprocess.run([sys.executable, "-B", str(here / "standins.py"), str(t / "m"), str(t / "r.json"), "--arch", arch],
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

code, out = run(None)
print("unchanged: exit", code)
caught = 0
for name, plant in PLANTS.items():
    c, o = run(plant)
    ok = c != 0 and ("FAIL" in o)          # a crash is not a catch
    caught += ok
    print("%-36s exit %d %s" % (name, c, "caught" if ok else "MISSED: " + o[-300:]))
print("caught %d of %d" % (caught, len(PLANTS)))
sys.exit(0 if code == 0 and caught == len(PLANTS) else 1)
