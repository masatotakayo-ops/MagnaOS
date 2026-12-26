"""One planted break per clause; each must make tests/test_mocks.py fail."""
import os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
M, D = "aurora_slice/mocks.py", "aurora_slice/demo.py"
BREAKS = [
 ("unwired adapter answers", M, 'raise perm.Refused("%s is not wired', 'return {}\n        raise perm.Refused("%s is not wired'),
 ("adapter rule overridden", M, '        self.adapters["noca"].hover =', '        self.adapters["noca"].validate = lambda *a: None\n        self.adapters["noca"].hover ='),
 ("no signed declaration", M, '            self._sign("declared"', '            0 and self._sign("declared"'),
 ("calls not counted", M, '.get(name, 0) + 1', '.get(name, 0)'),
 ("tampered ledger accepted", M, '    if not ledger.check():', '    if False:'),
 ("a not-run item dropped", M, '"Incus": None, ', '') ,
 ("idle stand-in claims cover", M, 'if r["mocked"][by]["calls"] else', 'if True else'),
 ("reply field invented", M, '            return self._reply(task, answer, 6 if t["resumed"] else 2)', '            return dict(self._reply(task, answer, 6 if t["resumed"] else 2), mock=True)'),
 ("resume without an answer", M, 'if not t["answer"] or t["resumed"]:', 'if t["resumed"]:'),
 ("any request id taken", M, 'flags.get("request_id") != asked or ', ''),
 ("second run taken", M, '            if task in self.tasks:', '            if False:'),
 ("fence leaves sockets", M, 'socket.socket.connect = socket.socket.connect_ex = ', ''),
 ("fence leaves programs", M, 'subprocess.Popen.__init__ = os.system = ', 'os.system = '),
 ("story outside fence", D, 'with mocks.fence():', 'if True:'),
]
caught = 0
for name, rel, old, new in BREAKS:
    tmp = tempfile.mkdtemp()
    for d in ("aurora_contracts", "aurora_slice", "tests"):
        shutil.copytree(os.path.join(HERE, d), os.path.join(tmp, d))
    path = os.path.join(tmp, rel); src = open(path).read()
    if src.count(old) != 1:
        sys.exit("anchor not found once: %s" % name)
    open(path, "w").write(src.replace(old, new))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests"], cwd=tmp, capture_output=True, text=True, timeout=60)
    caught += r.returncode == 1
    print("%s: %s" % ("caught" if r.returncode == 1 else "MISSED(%d)" % r.returncode, name))
    shutil.rmtree(tmp)
print("%d of %d planted breaks caught" % (caught, len(BREAKS)))
