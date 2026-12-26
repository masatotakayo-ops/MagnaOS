"""E0075's sweep on this master: a kill after every ledger write and outside effect, then a restart,
ends like an unbroken run, also when the person rejected or approved a worker's own request.
The double sweep is by hand: python3 crash.py --story clean --stand-in-signature"""
import os, subprocess, sys
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

@pytest.mark.parametrize("story", ["clean", "reject", "approve", "jail"])
def test_a_kill_at_any_write_ends_the_same(story):
    if story == "jail" and os.geteuid() != 0:
        pytest.skip("the Linux jail needs root")
    p = subprocess.run([sys.executable, "-B", "crash.py", "--story", story, "--single", "--stand-in-signature"],
                       cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stdout + p.stderr
