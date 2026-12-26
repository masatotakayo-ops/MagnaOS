import sys, subprocess
sys.path.insert(0, "/m")
from aurora_slice import hands
r = subprocess.run(hands.jailed("print('hi')"), capture_output=True, text=True, env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin"})
print("rc", r.returncode, r.stdout.strip(), r.stderr.strip()[:400])
