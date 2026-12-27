"""python3 -B plants.py : three breaks on a copy of tree/, each must turn the windows walk red (no Docker)."""
import os, shutil, subprocess, sys, tempfile
W = os.path.dirname(os.path.abspath(__file__))
PLANTS = [("word", "aurora_slice/arabic.js", "'No meetings yet.':", "'No meetings yet!':", "meetings", "No meetings yet|No meetings"),
          ("word-places", "aurora_slice/arabic.js", "'Save file':", "'Save file!':", "files", "Save file"),
          ("sample", "aurora_slice/places_screen.js", "if(APPS[id]) Object.assign", "if(APPS[id]&&id!=='flows') Object.assign", "flows", "shown, no Latin")]
for name, f, old, new, only, _ in PLANTS:
    t = tempfile.mkdtemp() + "/t"; shutil.copytree(W + "/tree", t)
    s = open(t + "/" + f, encoding="utf-8").read(); assert s.count(old) == 1, name
    open(t + "/" + f, "w", encoding="utf-8").write(s.replace(old, new))
    if name == "word":                       # a room would hide the empty-list sentence
        h = open(W + "/harness.py").read().replace('rooms = {"plant-standup": [{"identity": "agent:plant:yield-analyst"}]}', "rooms = {}")
        open(W + "/out/harness_norooms.py", "w").write(h)
    run = W + ("/out/harness_norooms.py" if name == "word" else "/harness.py")
    r = subprocess.run([sys.executable, "-B", run, t, t + "/deploy/arabic_windows.js"], env=dict(os.environ, ONLY=only), capture_output=True, text=True, timeout=280)
    red = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
    print("%s  plant %s: %s" % ("RED " if r.returncode and red else "MISSED", name, (red[:1] or [""])[0][:200]))
