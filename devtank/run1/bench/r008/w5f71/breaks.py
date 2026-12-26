import pathlib, shutil, subprocess, sys, tempfile
F = "aurora_contracts/adapters/agentverse.py"
B = [("or hidden(rel.split(\"/\"))", ""), ("    if hidden(os.path.relpath", "    if False and hidden(os.path.relpath"),
     ("rel != rel.strip() or ", ""), ('("/", "~")', '("/",)'), ("NAME.fullmatch", "NAME.match"),
     ('if op.name == "write_file":', 'if False:')]
n = 0
for old, new in B:
    t = pathlib.Path(tempfile.mkdtemp(), "c"); shutil.copytree("master", t)
    f = t / F; s = f.read_text(); assert old in s, old; f.write_text(s.replace(old, new, 1))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider",
                        "tests/test_agentverse_wire.py", "tests/test_adapters.py"], cwd=t, capture_output=True)
    n += r.returncode == 1
    print("break", repr(old), "caught" if r.returncode == 1 else "MISSED")
print("breaks caught: %d of %d" % (n, len(B)))
