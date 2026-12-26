#!/usr/bin/env python3
"""Check a skill folder before it is packaged as an update.

Usage: python3 skillcheck.py <skill-folder> [<saved-skill-folder>]

Reports, and exits 1 on any of them:
  - a long line or paragraph that appears more than once in SKILL.md (an edit applied twice);
  - a missing or unchanged `Skill version` line when a saved copy is given;
  - a missing CHANGELOG.md entry for the current version;
  - statements in SKILL.md that the script no longer supports (a few known stale phrases).
Added after the cable-free energy run found the saved SKILL.md with eleven passages saved two or three times.
"""
import re
import sys
from pathlib import Path

STALE = [
    ("each cut at 300 characters", "open questions are cut at OPENQ_MAX (900), see swarm.py"),
    ("At master gates (G4 on)", "G2 is a merge gate too, see MASTER_GATES in swarm.py"),
    ("G2, G4 to G7", "G3 is a merge gate too (model with its ledger), see MASTER_GATES in swarm.py"),
    ("small script that loads `swarm.py` as a module", "a gate is carried forward with `gate --carry`"),
    ("were cut.", "openq refuses an over-long question, it no longer cuts"),
    ("Scientifically sound and commercially valuable", "the three rules changed on 21 December: commercial value sits in rule 3"),
    ("three conditions", "the purpose test speaks of three pillars, in the owner's words"),
    ("three rules every run must keep meeting", "the purpose test speaks of three pillars since version 12"),
    ("A rule that is not met stops the rounds", "since version 12 only pillar 1 or 3 stops the rounds; pillar 2 starts the realization search"),
]


def version(text):
    m = re.search(r"^Skill version:\s*(\d+)", text, re.M)
    return int(m.group(1)) if m else None


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    root = Path(sys.argv[1])
    text = (root / "SKILL.md").read_text(encoding="utf-8")
    bad = 0
    seen = {}
    for i, line in enumerate(text.split("\n"), 1):
        key = line.strip()[:70]
        if len(line.strip()) >= 90:
            if key in seen:
                print("DUPLICATE  line %d repeats line %d: %s..." % (i, seen[key], key[:60]))
                bad += 1
            else:
                seen[key] = i
    heads = [l for l in text.split("\n") if l.startswith("## ")]
    for h in set(heads):
        if heads.count(h) > 1:
            print("DUPLICATE  section heading appears %d times: %s" % (heads.count(h), h))
            bad += 1
    for phrase, why in STALE:
        if phrase in text:
            print("STALE      '%s' (%s)" % (phrase, why))
            bad += 1
    v = version(text)
    if v is None:
        print("VERSION    no 'Skill version: N' line in SKILL.md")
        bad += 1
    log = root / "CHANGELOG.md"
    if not log.exists():
        print("CHANGELOG  CHANGELOG.md is missing")
        bad += 1
    elif v is not None and not re.search(r"^## Version %d\b" % v, log.read_text(encoding="utf-8"), re.M):
        print("CHANGELOG  no '## Version %d' entry in CHANGELOG.md" % v)
        bad += 1
    if len(sys.argv) > 2:
        old = version((Path(sys.argv[2]) / "SKILL.md").read_text(encoding="utf-8"))
        if old is not None and v is not None and v <= old:
            print("VERSION    version %d is not above the saved version %d" % (v, old))
            bad += 1
    print("skillcheck: %s (%d problem%s), SKILL.md %d characters, version %s"
          % ("FAIL" if bad else "OK", bad, "" if bad == 1 else "s", len(text), v))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
