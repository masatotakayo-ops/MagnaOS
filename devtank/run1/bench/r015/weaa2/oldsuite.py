"""The five new planted breaks (indices 70..75 minus none) against the suite without tests/test_worker_plug.py."""
import os, shutil, sys, tempfile, subprocess
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "master")
sys.path.insert(0, M)
import breaks_slice as b
new = [i for i, (m, o, n) in enumerate(b.B) if any(k in o for k in ("as f:\n            return json.load(f)", "self.worker_sent()", 't["sent"]', '"sent": t.get', "w.hands, w.jail"))]
src = tempfile.mkdtemp()
shutil.copytree(M, src, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "test_worker_plug.py"))
open(os.path.join(src, "tests", "test_worker_plug.py"), "w").write("")
b.HERE = src
res = [(i, b.one((i, b.B[i]))) for i in new]
print("new plants %s; survive the old suite: %d of %d" % (new, sum(r is not None for _, r in res), len(res)))
for i, r in res:
    print(i, "survived" if r else "caught")
