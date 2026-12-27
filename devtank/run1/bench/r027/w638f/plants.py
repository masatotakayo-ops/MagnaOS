"""python3 -B plants.py : remove one guard at a time on a copy; the guard's tests must turn red."""
import os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
PLANTS = [
 ("only engine threads are guarded", "aurora_slice/egress.py", "if not fenced and _process is None:", "if not fenced:"),
 ("setting read once at start", "aurora_slice/egress.py", "    _process = (airgapped, record)", "    was = airgapped()\n    _process = (lambda: was, record)"),
 ("unreadable setting counts as off", "aurora_slice/egress.py", "    except Exception:\n        return True", "    except Exception:\n        return False"),
 ("only loopback is inside (E0127)", "aurora_slice/egress.py", "    if host in names:\n        return True\n    if _ip", "    return False\n    if _ip"),
 ("every private address is inside", "aurora_slice/egress.py", "    if local(host):\n        return True\n    names", "    if local(host) or (_ip(host) and _ip(host).is_private):\n        return True\n    names"),
 ("name lookups unguarded", "aurora_slice/egress.py", '"socket.getaddrinfo": 0,\n       "socket.gethostbyname": 0}', "}"),
 ("model service trusts a missing statement", "deploy/staging/model.py", '!= "off"', '== "on"'),
 ("model service refusal not recorded", "aurora_slice/egress.py", "def _refusal(target):\n    record(target)", "def _refusal(target):\n    pass"),
]
red = 0
for name, f, old, new in PLANTS:
    with tempfile.TemporaryDirectory() as t:
        d = os.path.join(t, "m")
        shutil.copytree(os.path.join(HERE, "master"), d, ignore=shutil.ignore_patterns("__pycache__"))
        s = open(os.path.join(d, f)).read()
        assert s.count(old) == 1, name
        open(os.path.join(d, f), "w").write(s.replace(old, new))
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_airgap_guard.py"],
                           cwd=d, capture_output=True, text=True, timeout=120)
        red += r.returncode != 0
        print("%s  %s | %s" % ("RED  " if r.returncode else "GREEN", name, r.stdout.strip().splitlines()[-1]))
print("%d of %d planted breaks red" % (red, len(PLANTS)))
