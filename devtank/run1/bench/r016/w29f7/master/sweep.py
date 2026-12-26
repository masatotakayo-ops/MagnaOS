"""Kill the story after every single ledger line, restart it, and see how it ends.  python3 sweep.py"""
import concurrent.futures as cf, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))

def one(n):
    folder = tempfile.mkdtemp()
    kill = lambda point: subprocess.run([sys.executable, "-B", os.path.join(HERE, "tests", "kill_at.py"), folder, point],
                                        capture_output=True, text=True, timeout=60)
    if kill("line:%d" % n).returncode != 9:
        return n, "past the end"
    again = kill("go")
    v = subprocess.run([sys.executable, "-B", "-m", "aurora_slice.verify", folder], cwd=HERE, capture_output=True, text=True)
    end = " ".join(again.stdout.split()) or again.stderr.strip().split("\n")[-1]
    return n, end if v.returncode == 0 else end + " | " + v.stdout.strip()

with cf.ThreadPoolExecutor(3) as ex:
    res = [r for r in ex.map(one, range(1, 61)) if r[1] != "past the end"]
good = [n for n, e in res if e == "done 1 2 2 1"]
print("state messages asked answered jobs")
print("kill points: %d, same end as an unbroken run: %d" % (len(res), len(good)))
for n, e in res:
    if n not in good:
        print("  after line %d: %s" % (n, e))
sys.exit(0 if len(good) == len(res) else 1)
