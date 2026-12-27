"""python3 -B plants.py : remove one guard at a time from a copy of master/; the named unit tests must turn red."""
import os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
A, O, E = "tests/test_airgap_guard.py", "tests/test_outage_notice.py", "aurora_slice/egress.py"
PLANTS = [
 ("only engine threads are guarded", E, "if not fenced and _process is None:", "if not fenced:", A),
 ("setting read once at start", E, "    _process = (airgapped, record)", "    was = airgapped()\n    _process = (lambda: was, record)", A),
 ("unreadable setting counts as off", E, "    except Exception:\n        return True", "    except Exception:\n        return False", A),
 ("only loopback is inside", E, "    if host in names:\n        return True\n    if _ip", "    return False\n    if _ip", A),
 ("every private address is inside", E, "    if local(host):\n        return True\n    names", "    if local(host) or (_ip(host) and _ip(host).is_private):\n        return True\n    names", A),
 ("name lookups unguarded", E, '"socket.getaddrinfo": 0,\n       "socket.gethostbyname": 0}', "}", A),
 ("model service trusts a missing statement", "deploy/staging/model.py", '!= "off"', '== "on"', A),
 ("model service refusal not recorded", E, "def _refusal(target):\n    record(target)", "def _refusal(target):\n    pass", A),
 ("one miss is an outage", "aurora_slice/outage.py", 's["fails"] >= FAILS', 's["fails"] >= 1', O),
 ("a hung probe is not seen", "aurora_slice/outage.py", "or hung:", ":", O),
 ("a good answer does not clear", "aurora_slice/outage.py", 's["fails"], s["since"] = 0, None', "pass", O),
 ("a server error counts as there", "aurora_slice/outage.py", "if e.code >= 500:", "if False:", O),
 ("mail kept before delivery", "aurora_slice/mail.py", '        url = os.environ.get("AURORA_MAIL_URL")\n', '        sent.append(args)\n        url = os.environ.get("AURORA_MAIL_URL")\n', O),
 ("air-gapped probe still calls out", "aurora_slice/outage.py", "if egress.now_on() and not egress.inside(host):", "if False:", O),
 ("approval shown as JSON", "aurora_slice/core.py", "    if isinstance(value, dict):\n        return", "    if isinstance(value, dict):\n        return json.dumps(value)\n        return", O),
 ("unbacked windows painted over", "aurora_slice/truth.css", '[data-live="wall"],', "", "tests/test_truth.py"),
 ("places windows painted over", "aurora_slice/truth.css", '[data-live="inbox"],', "", "tests/test_truth.py"),
]
red = 0
for name, f, old, new, test in PLANTS:
    with tempfile.TemporaryDirectory() as t:
        d = shutil.copytree(os.path.join(HERE, "master"), os.path.join(t, "m"), ignore=shutil.ignore_patterns("__pycache__"))
        s = open(os.path.join(d, f)).read()
        assert s.count(old) == 1, name
        open(os.path.join(d, f), "w").write(s.replace(old, new))
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", test], cwd=d, capture_output=True, text=True, timeout=120)
        red += r.returncode != 0
        print("%s  %s | %s" % ("RED  " if r.returncode else "GREEN", name, r.stdout.strip().splitlines()[-1]), flush=True)
print("%d of %d planted breaks red" % (red, len(PLANTS)))
sys.exit(red != len(PLANTS))
