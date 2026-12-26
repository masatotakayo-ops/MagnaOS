"""Plant one fault at a time in airgap.py; the air-gap tests must fail for each."""
import os, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__))
BREAKS = [("if not self.on():", "if True:"),
          ("self.refuse(CLOUD_HOST)", "pass"),
          ('and self.label == "open"', ""),
          ('raise perm.Refused("air-gapped mode: %s is refused" % target)', "pass"),
          ("            g.refuse(target)\n", "            pass\n"),
          ('"socket.connect", "socket.sendto"', '"socket.connect", "socket.x"'),
          ('"socket.connect", "socket.sendto"', '"socket.x", "socket.sendto"'),
          ('"os.fork", "os.forkpty", "os.spawn"', '"x"'),
          ('"subprocess.Popen", "os.system"', '"x", "x"'),
          ('"ctypes.dlopen", "ctypes.dlsym"', '"x"'),
          ('if event == "urllib.Request":', 'if event == "x":'),
          ("on = [g for g in list(_guards) if g.on()]", "on = list(_guards)"),
          ("return ipaddress.ip_address(host.split(\"%\")[0]).is_loopback", "return False"),
          ('        if on != was:\n', '        if False:\n')]
caught = 0
src = open(os.path.join(H, "aurora_slice", "airgap.py")).read()
for a, b in [("", "")] + BREAKS:
    assert src.count(a) >= 1, a
    with tempfile.TemporaryDirectory() as t:
        for d in ("aurora_slice", "aurora_contracts", "tests"):
            shutil.copytree(os.path.join(H, d), os.path.join(t, d))
        open(os.path.join(t, "aurora_slice", "airgap.py"), "w").write(src.replace(a, b, 1) if a else src)
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider",
                            "tests/test_airgap.py"], cwd=t, capture_output=True, timeout=60)
        if not a:
            assert r.returncode == 0, "the unbroken copy must pass first: %s" % r.stdout[-2000:]
            continue
        caught += r.returncode != 0
        if r.returncode == 0:
            print("MISSED", a)
print("%d of %d planted breaks caught" % (caught, len(BREAKS)))
