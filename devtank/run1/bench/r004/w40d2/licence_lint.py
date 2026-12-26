#!/usr/bin/env python3
"""python3 licence_lint.py MASTER.md : every line naming a licence must cite, on that line, a path:line that says it.
Paths: clone paths are under the bench clones; upstream/ and ev/ are beside this script; run1: is the run folder.
Summary files never count. Lines starting 'Gate rule:' state policy, not a licence fact, and are counted apart.
Limit: it checks the licence family, and in the component table the clone folder, not legal meaning."""
import os, re, sys
W = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(W + "/../../..")
B = "/tmp/claude-0/s/810509977660/bench"
FAM = {  # name in the text : what the cited line must say
 "Apache": (r"Apache", r"Apache"), "MIT": (r"\bMIT\b", r"\bMIT\b"), "AGPL": (r"AGPL", r"AFFERO|AGPL"),
 "GPL": (r"(?<![AL])GPL", r"GNU GENERAL PUBLIC|(?<![AL])GPL"), "LGPL": (r"LGPL", r"LGPL|LESSER"),
 "MPL": (r"\bMPL\b", r"MPL|Mozilla"), "BSD": (r"\bBSD\b", r"BSD|Redistribution and use"),
 "SSPL": (r"SSPL", r"SSPL|Server Side Public"), "RSAL": (r"RSAL", r"RSAL|Redis Source Available"), "EPL": (r"\bEPL\b", r"\bEPL\b"),
 "LiveKit model": (r"LiveKit Model License|MODEL_LICENSE", r"LIVEKIT MODEL LICENSE|LiveKit Model License|LiveKit-Model"),
 "Sustainable Use": (r"Sustainable Use", r"Sustainable Use")}
CITE = re.compile(r"(?<![\w./-])((?:run1:)?[\w@.-]+(?:/[\w@.+-]+)*\.?[\w]*):(\d+)(?:-(\d+))?")
SUMMARY = ("licences.txt", "bom.json", "licence_gate.out", "gate.out")
def resolve(p):
    if p.startswith("run1:"): return os.path.join(R, p[5:])
    if p.startswith(("upstream/", "ev/")): return os.path.join(W, p)
    return os.path.join(B, p)
def said(p, a, b):
    f = resolve(p)
    if os.path.basename(p) in SUMMARY or not os.path.isfile(f): return ""
    l = open(f, errors="replace").read().split("\n")
    return " ".join(l[a-1:(b or a)]) if 0 < a <= len(l) else ""
DIRS = {"AgentVerse OS":"AgentVerse-OS","NOCA":"NOCA","OpenShell":"OpenShell","Freefall":"freefall","Skyfall":"skyfall",
        "Hover":"hover","Block Buzz":"buzz","LiveKit server":"livekit","LiveKit agents":"agents","Tauri":"tauri"}
def lint(text):
    bad, facts, rules, cites = [], 0, 0, set()
    for n, line in enumerate(text.split("\n"), 1):
        if line.startswith("Gate rule:"): rules += 1; continue
        found = [(m.group(1), int(m.group(2)), int(m.group(3) or 0)) for m in CITE.finditer(line)]
        prose = CITE.sub(" ", line)
        prose = re.sub(r"\S*/\S+", " ", prose)          # bare paths are not licence names
        names = [k for k, (t, _) in FAM.items() if re.search(t, prose)]
        if not names: continue
        texts = [said(*c) for c in found]
        for k in names:
            facts += 1
            if not any(re.search(FAM[k][1], t) for t in texts): bad.append((n, k, line[:90]))
        cites |= {c for c, t in zip(found, texts) if t and any(re.search(s, t) for _, s in FAM.values())}
        m = re.match(r"\| component (.+?) \|", line)
        if m:
            d = DIRS[m.group(1)]
            for p, a, b in found:
                if not p.startswith(d + "/"): bad.append((n, "wrong folder " + p, line[:90]))
    return bad, facts, rules, cites
if __name__ == "__main__":
    bad, facts, rules, cites = lint(open(sys.argv[1]).read())
    if "-v" in sys.argv:
        for c in sorted(cites): print(f"{c[0]}:{c[1]}: {said(*c).strip()[:100]}")
    for b in bad[: int(os.environ.get("SHOW", 200))]: print("line %d: %s has no citation that says it: %s" % b)
    print(f"LICENCE FACTS={facts} UNSUPPORTED={len(bad)} rule lines={rules} supporting citations={len(cites)}")
    sys.exit(1 if bad else 0)
