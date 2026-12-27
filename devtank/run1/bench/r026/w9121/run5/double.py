"""E0075's double kill on this master: kill after ledger line N, restart and kill after its line M, restart
and finish. python3 double.py [step_N] [step_M]   (coarse by default: every 4th N, every 3rd M)"""
import concurrent.futures as cf, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
GOOD = ["done", "1", "2", "2", "1"]

def run(folder, point):
    return subprocess.run([sys.executable, "-B", os.path.join(HERE, "tests", "kill_at.py"), folder, point],
                          capture_output=True, text=True, timeout=60)

def verified(folder):
    return subprocess.run([sys.executable, "-B", "-m", "aurora_slice.verify", folder], cwd=HERE,
                          capture_output=True).returncode == 0

def first(n, step_m):
    base = tempfile.mkdtemp()
    if run(base, "line:%d" % n).returncode != 9:
        return []
    out, m = [], 1
    while True:
        folder = tempfile.mkdtemp()
        shutil.copytree(base, folder, dirs_exist_ok=True)
        second = run(folder, "line:%d" % m)
        if second.returncode != 9:                       # the second life finished before line m
            shutil.rmtree(folder)
            return out
        end = run(folder, "go")
        out.append((n, m, end.stdout.split() == GOOD and verified(folder), end.stdout.strip() or end.stderr[-200:]))
        shutil.rmtree(folder)
        m += step_m

if __name__ == "__main__":
    step_n, step_m = (int(x) for x in (sys.argv[1:] + ["4", "3"])[:2])
    with cf.ThreadPoolExecutor(3) as ex:
        got = [r for rows in ex.map(lambda n: first(n, step_m), range(1, 56, step_n)) for r in rows]
    bad = [r for r in got if not r[2]]
    print("double kills: %d of %d ended done, 1 message, 2 approvals, ledger verified (every %dth first, %dth second line)"
          % (len(got) - len(bad), len(got), step_n, step_m))
    for r in bad[:10]:
        print("BAD", r)
    sys.exit(1 if bad or not got else 0)
