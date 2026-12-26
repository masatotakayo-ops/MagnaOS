# python3 ../plants.py FIRST LAST   (run from a copy of master): contract plants FIRST..LAST-1 of breaks.py
import concurrent.futures as cf, runpy, sys, time
sys.path.insert(0, "."); import check
b = runpy.run_path("breaks.py")["BREAKS"][int(sys.argv[1]):int(sys.argv[2])]
t = time.time()
with cf.ThreadPoolExecutor(4) as ex:
    res = list(ex.map(check.plant, b))
bad = [(x[1], x[2], r[1]) for x, r in zip(b, res) if r[1] is not None]
print("plants %s..%s: caught %d of %d (%.0f s)" % (sys.argv[1], sys.argv[2], len(b) - len(bad), len(b), time.time() - t))
for row in bad:
    print("MISSED", row)
