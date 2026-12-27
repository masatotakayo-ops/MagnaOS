"""python3 -B plants.py : one break per guard on a copy, then the unbroken tree."""
import os, shutil, subprocess, sys, tempfile
W = os.path.dirname(os.path.abspath(__file__))
PLANTS = [("an em dash in one Arabic value", "arabic_windows.js", '"اليوم"', '"اليوم \u2014"'),
          ("words served after the translator", "brand.py", '_script("arabic_windows.js") + b"</script><script>" + _script("arabic.js")', '_script("arabic.js") + b"</script><script>" + _script("arabic_windows.js")'),
          ("one toast title lost", "arabic_windows.js", '"Issue reported":', '"Issue gone":'),
          ("translator ignores the words", "arabic.js", "for(const k in MORE.d)", "for(const k in {})"),
          ("unbroken", None, None, None)]
for name, f, a, b in PLANTS:
    t = tempfile.mkdtemp(); shutil.copytree(W + "/tree", t + "/m")
    if f:
        p = t + "/m/aurora_slice/" + f; s = open(p, encoding="utf-8").read(); assert a in s, name
        open(p, "w", encoding="utf-8").write(s.replace(a, b, 1))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_arabic_windows.py"], cwd=t + "/m", capture_output=True, text=True)
    print("%-36s %s" % (name, r.stdout.strip().splitlines()[-1])); shutil.rmtree(t)
