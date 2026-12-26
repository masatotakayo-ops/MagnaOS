"""One planted break at a time in the assistant and the story wiring; the tests must fail for each."""
import pathlib, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent
A, C = "aurora_slice/assistant.py", "aurora_slice/core.py"
B = [(A, 'r"^(?:yes,? )?(?:please )?start the worker$"', 'r"^(?:yes,? )?(?:please )?(?:start the worker)?.*$"'),
     (A, 'r"^(?:yes,? )?(?:please )?send it', 'r"^(?:.*? )?send it'),
     (A, '(d["item"]["effect"] == "send") == bool(send)\n                and ', ''),
     (A, 'and (not send or s.plan[d["job"]]["channel"] == send[1].replace(" ", "-"))', ''),
     (A, 'if len(want) != 1:', 'if not want:'),
     (A, 's.cancel(live[0].id, p)', 'pass'),
     (C, 'for v in (t.format(**f) for t in self.story["must_say"]))', 'for v in ("Line %s" % f["line"],))'),
     (C, 'self.data_class = self.story["class"]', 'self.data_class = "internal"')]
caught = 0
for i, (name, a, b) in enumerate(B):
    with tempfile.TemporaryDirectory() as d:
        for n in ("aurora_slice", "aurora_contracts", "tests"):
            shutil.copytree(HERE / n, pathlib.Path(d) / n)
        f = pathlib.Path(d) / name
        s = f.read_text()
        assert s.count(a) == 1, ("anchor", a)
        f.write_text(s.replace(a, b))
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests"], cwd=d, capture_output=True)
        caught += r.returncode != 0
        if r.returncode == 0:
            print("SURVIVED", i, a[:60])
print("caught %d of %d" % (caught, len(B)))
