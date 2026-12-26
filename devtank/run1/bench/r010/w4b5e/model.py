#!/usr/bin/env python3
"""MASTER G2 contracts, round 10. The model is the package in ./master; this script runs it.

  python3 model.py            one command on a copy with an empty HOME: tests and planted breaks
  python3 model.py --drift    also against the pinned clones, mockup, and real NOCA CLI (stub model)
  python3 model.py --old      the new tests against E0053's package (they must fail there)
  python3 model.py --rebuild  rebuild ./master from E0053 step by step (build.sh), suite after each step

Predicts (measured 26 December 2026): empty copy 440 of 450 tests pass (10 drift skips), 21 contracts,
171 of 171 planted breaks caught; with clones 450 of 450; Spec Kit analyze 0 findings in 55 features;
--old: 15 failed, 126 passed.

Merged, in this order, with the pass count after each step (rebuild):
  E0053 base 355 (leading master; chosen over E0052, whose rules allow an agent Owner and a guest read)
  E0049 358  analyze fixes (372 findings, 226 critical, down to 0)
  E0054 372  Ask as a settings source with undo, Buzz agent-group mapping
  new   382  joiner and approver clearance, new group label recorded once (trunk slot 2)
  E0051 389  NOCA approve, deny, resume (chosen over E0050: it is the one that runs deny on real NOCA)
  new   392  paused and interrupted NOCA workers hold the job (rest of trunk slot 3)
  E0044 and E0048 440  dot files refused; pinned RS256 front (28 bad tokens), now reading aurora_grants
E0047 (with E0043, E0045, E0046) is inside E0053.

Two changes to earlier behaviour: E0054's new groups were refused as unknown places by E0053's rule,
so create_group now records the place; E0053's test that let an approver without the area grant release
a confidential post now gives that approver the grant.

Valid for: Python 3.11 or later with pytest; clones at the pinned commits for --drift. Refused outside.
Not covered: no live Buzz, LiveKit, Keycloak, or cloudd; NOCA with a stub model and local_file only;
group records, pending approvals, NOCA bridge state, and Ask undo are lost on restart; a create_group
with no label is recorded as open; one with no channel id is not recorded; job.release does not itself
check clearance; trunk slot 4 (unread reuse candidates) is not closed here.
"""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

H = Path(__file__).resolve().parent
RUN = H.parents[2]
CLONES = os.environ.get("AURORA_CLONES", "/tmp/claude-0/s/810509977660/bench")

def main(a):
    if sys.version_info < (3, 11):
        sys.exit("REFUSED: needs Python 3.11 or later")
    try:
        import pytest  # noqa
    except ImportError:
        sys.exit("REFUSED: needs pytest")
    if a[:1] == ["--old"]:
        return subprocess.call(["sh", str(H / "old.sh")])
    if a[:1] == ["--rebuild"]:
        return subprocess.call(["sh", str(H / "build.sh")])
    if a[:1] == ["--drift"]:
        if not Path(CLONES, "NOCA").is_dir():
            sys.exit("REFUSED: no clones at %s" % CLONES)
        return subprocess.call([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"],
                               cwd=H / "master", env=dict(os.environ, AURORA_CLONES=CLONES, AURORA_RUN=str(RUN)))
    if a:
        sys.exit("REFUSED: unknown switch %s" % a)
    with tempfile.TemporaryDirectory() as t:
        shutil.copytree(H / "master", Path(t, "m"), ignore=shutil.ignore_patterns("__pycache__"))
        env = {"PATH": os.environ["PATH"], "HOME": t, "CHECK_JOBS": os.environ.get("CHECK_JOBS", "4")}
        return subprocess.call([sys.executable, "-B", str(Path(t, "m", "check.py"))], env=env)

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
