#!/usr/bin/env python3
"""python3 refs.py MATRIX.md : resolve EVERY evidence reference from the matrix's folder only (no roots),
with its line range inside the file. gapfind.py passes a covered row if any ONE reference exists."""
import os, re, sys
base = os.path.dirname(os.path.abspath(sys.argv[1]))
hdr, total, bad = None, 0, []
for line in open(sys.argv[1], encoding="utf-8").read().split("\n"):
    if not line.startswith("|"): hdr = None; continue
    c = [x.strip() for x in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
    if hdr is None: hdr = [x.lower() for x in c]; continue
    if "evidence" not in hdr or "status" not in hdr or set(c[0]) <= set("-: "): continue
    for t in re.split(r"[ ,;]+", c[hdr.index("evidence")].strip("` ")):
        if "/" not in t or t.startswith("http"): continue
        m = re.fullmatch(r"(.+?)(?::(\d+)(?:-(\d+))?)?", t); total += 1
        p = os.path.join(base, m[1])
        ok = os.path.isfile(p) and (not m[2] or 0 < int(m[2]) <= int(m[3] or m[2]) <= len(open(p, errors="replace").read().split("\n")))
        if not ok: bad.append((c[0], t))
for b in bad[:int(os.environ.get("SHOW", 5))]: print("UNRESOLVED %s %s" % b)
print(f"REFS={total} UNRESOLVED={len(bad)}")
sys.exit(1 if bad else 0)
