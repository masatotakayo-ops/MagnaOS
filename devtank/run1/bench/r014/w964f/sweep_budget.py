"""Kill after every ledger line with a budgeted story (cost 96 of 120), restart, count the pay and the warn.
python3 sweep_budget.py <master dir>"""
import concurrent.futures as cf, json, os, shutil, subprocess, sys, tempfile
T = os.path.join(tempfile.mkdtemp(), "c")
shutil.copytree(sys.argv[1], T, ignore=shutil.ignore_patterns("__pycache__"))
p = os.path.join(T, "aurora_slice", "config", "story.json")
story = dict(json.load(open(p)), cost=96, desktop_budget=120)
json.dump(story, open(p, "w"))
with open(os.path.join(T, "tests", "kill_at.py"), "a") as f:
    f.write('print("spent", s.jobs["J1"].spent_money, "warns", sum(e["type"] == "budget.warn" for e in events))\n')

def one(n):
    d = tempfile.mkdtemp()
    run = lambda pt: subprocess.run([sys.executable, "-B", os.path.join(T, "tests", "kill_at.py"), d, pt],
                                    capture_output=True, text=True, timeout=60, env={"HOME": d, "PATH": os.environ["PATH"]})
    if run("line:%d" % n).returncode != 9:
        return n, None
    r = run("go")
    return n, " ".join(r.stdout.split()) or r.stderr.strip().split("\n")[-1]

with cf.ThreadPoolExecutor(2) as ex:
    res = [(n, e) for n, e in ex.map(one, range(1, 61)) if e]
want = "done 1 2 2 1 spent 96.0 warns 1"
bad = [(n, e) for n, e in res if e != want]
print("kill points %d, ending '%s': %d" % (len(res), want, len(res) - len(bad)))
for n, e in bad:
    print("  after line %d: %s" % (n, e))
