#!/usr/bin/env python3
"""python3 -B plant.py : damage copies of MASTER.md six ways; licence_lint must fail on each and pass the original."""
import re, licence_lint as LL
T = open("MASTER.md").read()
def once(old, new): assert old in T, old; return T.replace(old, new, 1)
def line(start, f): 
    l = next(x for x in T.split("\n") if x.startswith(start)); n = f(l); assert n != l, start; return T.replace(l, n, 1)
cases = {
 "citation removed": line("| component Hover |", lambda l: l.replace("hover/LICENSE:1", "").replace("hover/package.json:4", "")),
 "wrong line number": line("| component Freefall |", lambda l: re.sub(r"(freefall/(?:LICENSE|pyproject.toml)):\d+", r"\1:2", l)),
 "licence name changed": line("| component Skyfall |", lambda l: l.replace("| MIT |", "| Apache-2.0 |")),
 "summary file as evidence": line("| Komodo |", lambda l: re.sub(r"\[lic: [^\]]+\]", "[lic: ev/licences.txt:1]", l)),
 "other component's file": line("| component NOCA |", lambda l: l.replace("NOCA/LICENSE", "OpenShell/LICENSE")),
 "line past end of file": line("| Coder |", lambda l: re.sub(r"(upstream/coder.LICENSE):\d+", r"\1:99999", l))}
assert not LL.lint(T)[0], "original fails"
caught = 0
for k, v in cases.items():
    ok = bool(LL.lint(v)[0]); caught += ok; print(("CAUGHT " if ok else "MISSED ") + k)
print(f"planted defects caught {caught}/{len(cases)}")
