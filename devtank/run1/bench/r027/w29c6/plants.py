"""python3 -B plants.py : remove each guard in a copy of change/ and want tests/test_outage_notice.py red."""
import os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
PLANTS = [("one miss is an outage", "outage.py", 's["fails"] >= FAILS', 's["fails"] >= 1'),
          ("a hung probe is not seen", "outage.py", "or hung:", ":"),
          ("a good answer does not clear", "outage.py", 's["fails"], s["since"] = 0, None', "pass"),
          ("a server error counts as there", "outage.py", "if e.code >= 500:", "if False:"),
          ("mail kept before delivery", "mail.py", '        url = os.environ.get("AURORA_MAIL_URL")\n',
           '        sent.append(args)\n        url = os.environ.get("AURORA_MAIL_URL")\n')]
bad = 0
for name, f, a, b in PLANTS:
    d = tempfile.mkdtemp(); t = shutil.copytree(os.path.join(HERE, "change"), os.path.join(d, "t"))
    path = os.path.join(t, "aurora_slice", f); src = open(path).read(); assert src.count(a) == 1, name
    open(path, "w").write(src.replace(a, b))
    red = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_outage_notice.py"],
                         cwd=t, capture_output=True, timeout=120).returncode != 0
    print("RED  " if red else "GREEN", name); bad += not red; shutil.rmtree(d)
print("%d of %d plants red" % (len(PLANTS) - bad, len(PLANTS))); sys.exit(bad)
