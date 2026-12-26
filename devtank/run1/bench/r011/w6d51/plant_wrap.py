"""Plant: leave one public method unwrapped, run the story, see whether the completeness check fails."""
import json, sys, tempfile
from aurora_slice import ledger as L, story
sys.path.insert(0, "tests")
from test_slice_ledger import complete
orig = L.WorkLedger._wrap
used = set()
def spy(self, name, attr, fn):
    w = orig(self, name, attr, fn)
    def run(*a, **k):
        used.add((name, attr)); return w(*a, **k)
    return run
L.WorkLedger._wrap = spy
story.run(tempfile.mkdtemp() + "/r", mock=True, check=complete)
caught, silent = [], []
for target in sorted(used):
    L.WorkLedger._wrap = lambda self, n, a, fn: fn if (n, a) == target else orig(self, n, a, fn)
    try:
        story.run(tempfile.mkdtemp() + "/r", mock=True, check=complete)
        silent.append("%s.%s" % target)
    except AssertionError:
        caught.append("%s.%s" % target)
print("methods called:", len(used), "| unwrapping caught:", len(caught), "| not noticed (no own state, or recorded by a later commit):", silent)
