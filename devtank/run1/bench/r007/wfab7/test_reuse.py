#!/usr/bin/env python3
"""Run unplanted first, then remove each required line one at a time, then reverse meanings. From run1."""
import sys, re, pathlib, shutil, subprocess, tempfile
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import reuse_decision as R
M = sys.argv[1]; rows = R.rows(M)
miss = [i for i, (s, _) in rows.items() if s == "missing"]
plan = {i: (H / "specs" / i / "plan.md").read_text() for i in miss}
base = [x for i in miss for x in R.reuse_errors(i, plan[i], rows[i][1])]
assert not base, base
old = [i for i in miss if R.reuse_errors(i, (H.parents[1] / "r006/w8fc9/specs" / i / "plan.md").read_text(), rows[i][1])]
print(f"unplanted: 0 errors on {len(miss)} missing-row plans; original E0032 plans failing: {len(old)}/{len(miss)}")
n = c = 0
for i in miss:
    for l in R.reuse_block(i, rows[i][1]).splitlines():
        if l: n += 1; c += bool(R.reuse_errors(i, plan[i].replace(l + "\n", "", 1), rows[i][1]))
print(f"line removed: {c}/{n} caught")
rev = []
for i in miss:
    for a, b in [(r"(\*\*Decision\*\*: ).*", r"\1Adopted."), (r"(\*\*Licence\*\*: )[\w.-]+", r"\1AGPL-3.0"),
                 (r"(\*\*Candidate\*\*: ).*", r"\1`other/project`"), (r"(\*\*Reason\*\*.*?: )", r"\1not true that ")]:
        t = re.sub(a, b, plan[i], count=1); assert t != plan[i]; rev.append(bool(R.reuse_errors(i, t, rows[i][1])))
print(f"meaning reversed: {sum(rev)}/{len(rev)} caught, {len(rev)-sum(rev)} missed")
i = "calendar"; t = plan[i] + "\nReuse note: this candidate was adopted.\n"
print("limit: contradicting sentence added outside the section, caught:", bool(R.reuse_errors(i, t, rows[i][1])))
# whole checker, before and after
def l3(d):
    r = subprocess.run([sys.executable, str(H / "l3check.py"), str(d), "--matrix", M], capture_output=True, text=True)
    return r.stdout.splitlines()[-1]
print("new l3check, new specs:", l3(H / "specs"))
print("new l3check, E0032 specs:", l3(H.parents[1] / "r006/w8fc9/specs"))
assert c == n and all(rev) and len(old) == len(miss)
