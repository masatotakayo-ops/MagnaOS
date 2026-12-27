"""Each break on the served code must turn the walk red on its named rule. python3 -B plants.py"""
import os, shutil, subprocess, tempfile
W = os.path.dirname(os.path.abspath(__file__))
PLANTS = [
 ("paint rule off", "truth.css", ".win .wc > :not(", ".win .wc-off > :not(", "no mockup sample word"),
 ("home widgets back", "truth.css", "#en-srch > *, #tkChips, #sd-pick > *, #widgets, #bellN", "#en-srch > *, #tkChips, #sd-pick > *, #bellN", "no mockup sample word"),
 ("settings not redrawn", "settings_screen.js", "wc.appendChild(el); }", "}", "the live screens"),
 ("settings keeps old rows when unreachable", "settings_screen.js", "if(gone) gone.textContent='The service cannot be reached.'; return;", "return;", "reads blocked: Settings"),
 ("widgets read once", "truth.js", "askDraw(); setTimeout(pull,2000); }", "askDraw(); }", "a new job in the service"),
]
import sys
PLANTS = PLANTS[int(sys.argv[1]) if len(sys.argv) > 1 else 0:]
port = 19450
for name, f, a, b, rule in PLANTS:
    d = tempfile.mkdtemp(); shutil.copytree(os.path.join(W, "master"), d + "/m")
    p = d + "/m/aurora_slice/" + f
    s = open(p).read(); assert s.count(a) == 1, (name, s.count(a)); open(p, "w").write(s.replace(a, b))
    port += 1
    out = subprocess.run(["sh", W + "/local.sh", d + "/m", str(port)], capture_output=True, text=True, timeout=230).stdout
    red = [l for l in out.splitlines() if l.startswith("FAIL")]
    print("RED" if any(rule in l for l in red) else "GREEN", name, "->", "; ".join(l[6:90] for l in red), flush=True)
    shutil.rmtree(d)
