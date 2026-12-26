#!/usr/bin/env python3
"""python3 absolutize.py IN.md OUT.md : in every table's 'evidence' column, write clone paths as
absolute paths, so gapfind.py and matrixlint.py resolve them with no --roots. Other cells, ev/ and
URLs are left as they are. Idempotent."""
import re, sys
B = "/tmp/claude-0/s/810509977660/bench"
CLONES = "AgentVerse-OS|NOCA|OpenShell|freefall|skyfall|hover|buzz|livekit|agents|tauri"
REF = re.compile(r"(?<![^\s;,])(?=(?:%s)/)" % CLONES)
hdr, out, n = None, [], 0
for line in open(sys.argv[1], encoding="utf-8").read().split("\n"):
    if not line.startswith("|"):
        hdr = None
    else:
        c = re.split(r"(?<!\\)\|", line)
        if hdr is None:
            hdr = [x.strip().lower() for x in c]
        elif "evidence" in hdr:
            i = hdr.index("evidence")
            c[i], k = REF.subn(B + "/", c[i]); n += k
            line = "|".join(c)
    out.append(line)
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(out))
print(f"evidence references made absolute: {n}")
